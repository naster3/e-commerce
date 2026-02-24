"""Manual test notification endpoint."""

from __future__ import annotations

from datetime import UTC, datetime

from flask import jsonify, request

from infrastructure.auth.jwt import require_auth

from . import bp, get_notification_service


@bp.route("/notify/test", methods=["POST"])
@require_auth
def test_notification(current_user=None):
    """
    Test notification endpoint.
    Sends a test notification with optional inline content.
    """
    notification_service = get_notification_service()
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "No data provided"}), 400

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
        return jsonify({"error": "Failed to create notification"}), 500

    if "subject" in data:
        notification.subject = data.get("subject")
    if "message" in data:
        notification.body = data.get("message")

    success = notification_service.send_notification(notification)
    return (
        jsonify(
            {
                "id": str(notification.id),
                "status": notification.status.value,
                "success": success,
                "message": "Test notification sent" if success else "Test notification failed",
            }
        ),
        200 if success else 500,
    )
