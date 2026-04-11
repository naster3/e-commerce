"""Notification FastAPI routes."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy import text

from domain.entities.notification import NotificationStatus
from http_api.helpers import parse_int_query_param, parse_iso_datetime_param
from shared.http import JsonBodyError, json_response, parse_json_object


def create_notification_router(
    *,
    require_auth,
    db,
    redis_client,
    redis_required_for_health: bool,
    get_notification_repo,
    get_notification_service,
    get_settings,
    get_logger,
) -> APIRouter:
    router = APIRouter(prefix="/api/v1", tags=["notifications"])

    @router.get("/health")
    async def health():
        checks = {
            "database": False,
            "redis": False,
            "redis_required": redis_required_for_health,
            "timestamp": datetime.now(UTC).isoformat(),
        }
        try:
            with db.get_session() as session:
                session.execute(text("SELECT 1"))
            checks["database"] = True
        except Exception:
            route_logger = get_logger()
            route_logger.warning("Database health check failed", exc_info=True)

        try:
            checks["redis"] = redis_client.ping()
        except Exception:
            route_logger = get_logger()
            route_logger.warning("Redis health check failed", exc_info=True)

        redis_ok = checks["redis"] or not redis_required_for_health
        status_code = 200 if checks["database"] and redis_ok else 503
        return JSONResponse(
            status_code=status_code,
            content={"status": "healthy" if status_code == 200 else "unhealthy", "checks": checks},
        )

    @router.get("/metrics")
    async def metrics():
        return PlainTextResponse(
            generate_latest().decode("utf-8"),
            status_code=200,
            media_type=CONTENT_TYPE_LATEST,
        )

    @router.get("/notifications")
    async def list_notifications(request: Request, _user=Depends(require_auth)):
        notification_repo = get_notification_repo()
        status_str = request.query_params.get("status")
        if status_str:
            try:
                status = NotificationStatus(status_str)
            except ValueError:
                valid_statuses = [item.value for item in NotificationStatus]
                return json_response(
                    {"error": "Invalid status value", "valid_statuses": valid_statuses},
                    400,
                )
        else:
            status = None

        limit, limit_error = parse_int_query_param(request.query_params.get("limit"), default=100, min_value=1)
        if limit_error:
            return json_response({"error": f"Invalid limit: {limit_error}"}, 400)
        offset, offset_error = parse_int_query_param(request.query_params.get("offset"), default=0, min_value=0)
        if offset_error:
            return json_response({"error": f"Invalid offset: {offset_error}"}, 400)

        notifications = notification_repo.find_all(
            status=status,
            channel=request.query_params.get("channel"),
            user_id=request.query_params.get("user_id"),
            event_name=request.query_params.get("event_name"),
            from_date=parse_iso_datetime_param(request.query_params.get("from")),
            to_date=parse_iso_datetime_param(request.query_params.get("to")),
            limit=limit,
            offset=offset,
        )
        total = notification_repo.count(
            status=status,
            channel=request.query_params.get("channel"),
            user_id=request.query_params.get("user_id"),
            event_name=request.query_params.get("event_name"),
            from_date=parse_iso_datetime_param(request.query_params.get("from")),
            to_date=parse_iso_datetime_param(request.query_params.get("to")),
        )
        return {
            "notifications": [n.to_dict() for n in notifications],
            "total": total,
            "limit": limit,
            "offset": offset,
        }

    @router.get("/notifications/{notification_id}")
    async def get_notification(notification_id: str, _user=Depends(require_auth)):
        notification_repo = get_notification_repo()
        try:
            notif_id = UUID(notification_id)
        except ValueError:
            return json_response({"error": "Invalid notification ID"}, 400)

        notification = notification_repo.find_by_id(notif_id)
        if not notification:
            return json_response({"error": "Notification not found"}, 404)
        return notification.to_dict()

    @router.post("/notifications/{notification_id}/retry")
    async def retry_notification(notification_id: str, _user=Depends(require_auth)):
        notification_service = get_notification_service()
        try:
            notif_id = UUID(notification_id)
        except ValueError:
            return json_response({"error": "Invalid notification ID"}, 400)

        success = notification_service.retry_notification(notif_id)
        if success:
            return {"message": "Notification retry initiated"}
        return json_response({"error": "Failed to retry notification"}, 500)

    @router.post("/notify/test")
    async def test_notification(request: Request, _user=Depends(require_auth)):
        notification_service = get_notification_service()
        try:
            data = await parse_json_object(
                request,
                required=True,
                invalid_message="Invalid JSON payload",
                missing_message="No data provided",
                object_message="No data provided",
            )
        except JsonBodyError as exc:
            return json_response({"error": str(exc)}, 400)
        if not data:
            return json_response({"error": "No data provided"}, 400)

        event_data = {
            "event_id": f"test_{datetime.now(UTC).timestamp()}",
            "event_name": "test.notification",
            "occurred_at": datetime.now(UTC).isoformat(),
            "source": "manual-test",
            "version": "1.0",
            "data": {
                "user_id": data.get("user_id", "test-user"),
                "email": data.get("email"),
                "phone_e164": data.get("phone"),
                "subject": data.get("subject"),
                "message": data.get("message"),
            },
            "meta": {
                "locale": data.get("locale", "en"),
                "channel_preferences": data.get("channels", ["email"]),
            },
        }
        notification = notification_service.create_notification(event_data)
        if not notification:
            return json_response({"error": "Failed to create notification"}, 500)

        if "subject" in data:
            notification.subject = data.get("subject")
        if "message" in data:
            notification.body = data.get("message")

        success = notification_service.send_notification(notification)
        return JSONResponse(
            status_code=200 if success else 500,
            content={
                "id": str(notification.id),
                "status": notification.status.value,
                "success": success,
                "message": "Test notification sent" if success else "Test notification failed",
            },
        )

    @router.post("/webhooks/{source}")
    async def webhook(source: str, request: Request):
        route_logger = get_logger()
        service_settings = get_settings()
        notification_service = get_notification_service()

        webhook_keys = service_settings.parse_webhook_keys()
        api_key = request.headers.get("X-API-Key")
        if source not in webhook_keys or webhook_keys[source] != api_key:
            route_logger.warning("Invalid API key for source: %s", source)
            return json_response({"error": "Unauthorized"}, 401)

        try:
            event_data = await parse_json_object(
                request,
                required=True,
                invalid_message="Invalid JSON payload",
                missing_message="No data provided",
                object_message="No data provided",
            )
        except JsonBodyError as exc:
            return json_response({"error": str(exc)}, 400)
        if not event_data:
            return json_response({"error": "No data provided"}, 400)

        if "source" not in event_data:
            event_data["source"] = source

        notification = notification_service.create_notification(event_data)
        if not notification:
            return JSONResponse(
                status_code=202,
                content={"status": "skipped", "message": "Notification skipped by dedupe or user preferences"},
            )

        try:
            notification_service.send_notification(notification)
        except Exception as exc:
            route_logger.error("Failed to send notification: %s", exc)

        return JSONResponse(
            status_code=202,
            content={
                "id": str(notification.id),
                "status": notification.status.value,
                "message": "Notification created and queued",
            },
        )

    return router


