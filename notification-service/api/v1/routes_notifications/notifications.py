"""Notification query/retry endpoints."""

from __future__ import annotations

from uuid import UUID

from flask import jsonify, request

from domain.entities.notification import NotificationStatus
from infrastructure.auth.jwt import require_auth

from . import bp, get_notification_repo, get_notification_service
from .parsers import parse_int_query_param, parse_iso_datetime_param


@bp.route("/notifications", methods=["GET"])
@require_auth
def list_notifications(current_user=None):
    """
    List notifications with filters.
    Query params: status, channel, user_id, event_name, from, to, limit, offset.
    """
    notification_repo = get_notification_repo()

    status_str = request.args.get("status")
    if status_str:
        try:
            status = NotificationStatus(status_str)
        except ValueError:
            valid_statuses = [status.value for status in NotificationStatus]
            return jsonify({"error": "Invalid status value", "valid_statuses": valid_statuses}), 400
    else:
        status = None

    channel = request.args.get("channel")
    user_id = request.args.get("user_id")
    event_name = request.args.get("event_name")
    from_date = parse_iso_datetime_param("from")
    to_date = parse_iso_datetime_param("to")

    limit, limit_error = parse_int_query_param("limit", default=100, min_value=1)
    if limit_error:
        return jsonify({"error": limit_error}), 400
    if limit is None:
        return jsonify({"error": "Invalid limit"}), 400

    offset, offset_error = parse_int_query_param("offset", default=0, min_value=0)
    if offset_error:
        return jsonify({"error": offset_error}), 400
    if offset is None:
        return jsonify({"error": "Invalid offset"}), 400

    notifications = notification_repo.find_all(
        status=status,
        channel=channel,
        user_id=user_id,
        event_name=event_name,
        from_date=from_date,
        to_date=to_date,
        limit=limit,
        offset=offset,
    )
    total = notification_repo.count(
        status=status,
        channel=channel,
        user_id=user_id,
        event_name=event_name,
        from_date=from_date,
        to_date=to_date,
    )

    return (
        jsonify(
            {
                "notifications": [n.to_dict() for n in notifications],
                "total": total,
                "limit": limit,
                "offset": offset,
            }
        ),
        200,
    )


@bp.route("/notifications/<notification_id>", methods=["GET"])
@require_auth
def get_notification(notification_id, current_user=None):
    """Get notification by ID."""
    notification_repo = get_notification_repo()

    try:
        notif_id = UUID(notification_id)
    except ValueError:
        return jsonify({"error": "Invalid notification ID"}), 400

    notification = notification_repo.find_by_id(notif_id)
    if not notification:
        return jsonify({"error": "Notification not found"}), 404

    return jsonify(notification.to_dict()), 200


@bp.route("/notifications/<notification_id>/retry", methods=["POST"])
@require_auth
def retry_notification(notification_id, current_user=None):
    """Retry a failed notification."""
    notification_service = get_notification_service()

    try:
        notif_id = UUID(notification_id)
    except ValueError:
        return jsonify({"error": "Invalid notification ID"}), 400

    success = notification_service.retry_notification(notif_id)
    if success:
        return jsonify({"message": "Notification retry initiated"}), 200
    return jsonify({"error": "Failed to retry notification"}), 500
