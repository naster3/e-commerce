"""Webhook routes for notification-service."""

from __future__ import annotations

from flask import jsonify, request

from . import bp, get_logger, get_notification_service, get_settings


@bp.route("/webhooks/<source>", methods=["POST"])
def webhook(source):
    """
    Webhook endpoint for receiving events from other services.
    Validates API key before processing.
    """
    logger = get_logger()
    settings = get_settings()
    notification_service = get_notification_service()

    webhook_keys = settings.parse_webhook_keys()
    api_key = request.headers.get("X-API-Key")

    if source not in webhook_keys or webhook_keys[source] != api_key:
        logger.warning("Invalid API key for source: %s", source)
        return jsonify({"error": "Unauthorized"}), 401

    event_data = request.get_json(silent=True)
    if not isinstance(event_data, dict) or not event_data:
        return jsonify({"error": "No data provided"}), 400

    if "source" not in event_data:
        event_data["source"] = source

    notification = notification_service.create_notification(event_data)
    if not notification:
        return (
            jsonify(
                {
                    "status": "skipped",
                    "message": "Notification skipped by dedupe or user preferences",
                }
            ),
            202,
        )

    try:
        notification_service.send_notification(notification)
    except Exception as exc:
        logger.error("Failed to send notification: %s", exc)

    return (
        jsonify(
            {
                "id": str(notification.id),
                "status": notification.status.value,
                "message": "Notification created and queued",
            }
        ),
        202,
    )
