import sys
import types
from pathlib import Path
from datetime import datetime, timedelta, UTC, time
from typing import Any, List, Optional
from uuid import UUID

from flask import Flask
import jwt

if "redis" not in sys.modules:
    class _FakeRedisConnection:
        def setex(self, *args, **kwargs):
            return True

        def get(self, *args, **kwargs):
            return None

        def exists(self, *args, **kwargs):
            return 0

        def delete(self, *args, **kwargs):
            return 1

        def incr(self, *args, **kwargs):
            return 1

        def ping(self):
            return True

    fake_redis = types.ModuleType("redis")
    setattr(fake_redis, "from_url", lambda *args, **kwargs: _FakeRedisConnection())
    sys.modules["redis"] = fake_redis

if "pika" not in sys.modules:
    class _FakePikaConnection:
        def channel(self):
            return self

        def queue_declare(self, *args, **kwargs):
            return None

        def basic_qos(self, *args, **kwargs):
            return None

        def basic_consume(self, *args, **kwargs):
            return None

        def start_consuming(self):
            return None

        def stop_consuming(self):
            return None

        def exchange_declare(self, *args, **kwargs):
            return None

        def basic_publish(self, *args, **kwargs):
            return None

        def close(self):
            return None

    fake_pika = types.ModuleType("pika")
    setattr(fake_pika, "URLParameters", lambda url: url)
    setattr(fake_pika, "BlockingConnection", lambda *args, **kwargs: _FakePikaConnection())
    setattr(fake_pika, "BasicProperties", lambda **kwargs: kwargs)
    sys.modules["pika"] = fake_pika

SERVICE_ROOT = Path(__file__).resolve().parents[2]
if str(SERVICE_ROOT) not in sys.path:
    sys.path.insert(0, str(SERVICE_ROOT))

from api.v1 import routes_notifications  # noqa: E402
from infrastructure.auth.jwt import jwt_auth  # noqa: E402
from application.services.notification_service import NotificationService  # noqa: E402
from application.services.preference_service import PreferenceService  # noqa: E402
from application.services.template_service import TemplateService  # noqa: E402
from domain.entities.notification import Notification, NotificationStatus  # noqa: E402
from domain.repositories.notification_repo import NotificationRepository  # noqa: E402
from domain.entities.user_preference import UserPreference  # noqa: E402
from domain.value_objects.channel import Channel  # noqa: E402
from domain.value_objects.locale import Locale  # noqa: E402


class InMemoryNotificationRepo(NotificationRepository):
    def __init__(self) -> None:
        self._store: dict[UUID, Notification] = {}

    def save(self, notification: Notification) -> Notification:
        self._store[notification.id] = notification
        return notification

    def find_by_id(self, notification_id: UUID) -> Optional[Notification]:
        return self._store.get(notification_id)

    def find_by_event_id(self, event_id: str) -> Optional[Notification]:
        for notification in self._store.values():
            if notification.event_id == event_id:
                return notification
        return None

    def find_by_dedupe_key(self, dedupe_key: str) -> Optional[Notification]:
        for notification in self._store.values():
            if notification.dedupe_key == dedupe_key:
                return notification
        return None

    def find_all(
        self,
        status: Optional[NotificationStatus] = None,
        channel: Optional[str] = None,
        user_id: Optional[str] = None,
        event_name: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Notification]:
        notifications = list(self._store.values())
        if status is not None:
            notifications = [n for n in notifications if n.status == status]
        if channel is not None:
            notifications = [n for n in notifications if any(ch.value == channel for ch in n.channels)]
        if user_id is not None:
            notifications = [n for n in notifications if n.user_id == user_id]
        if event_name is not None:
            notifications = [n for n in notifications if n.event_name == event_name]
        if from_date is not None:
            notifications = [n for n in notifications if n.created_at >= from_date]
        if to_date is not None:
            notifications = [n for n in notifications if n.created_at <= to_date]
        return notifications[offset : offset + limit]

    def count(
        self,
        status: Optional[NotificationStatus] = None,
        channel: Optional[str] = None,
        user_id: Optional[str] = None,
        event_name: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
    ) -> int:
        return len(
            self.find_all(
                status=status,
                channel=channel,
                user_id=user_id,
                event_name=event_name,
                from_date=from_date,
                to_date=to_date,
                limit=len(self._store) or 1,
                offset=0,
            )
        )

    def find_retryable(self, limit: int = 100) -> List[Notification]:
        return []

    def find_dlq(self, limit: int = 100) -> List[Notification]:
        return []


class PreferenceServiceStub(PreferenceService):
    def __init__(self, preference: UserPreference, allowed_channels: set[Channel]) -> None:
        self.preference = preference
        self.allowed_channels = allowed_channels

    def get_user_preferences(self, user_id: str) -> UserPreference:
        return self.preference

    def get_enabled_channels(self, user_id: str, requested_channels: List[Channel]) -> List[Channel]:
        return [channel for channel in requested_channels if channel in self.preference.enabled_channels]

    def should_send_notification(
        self,
        user_id: str,
        channel: Channel,
        event_name: str,
        current_time: Optional[time] = None,
    ) -> bool:
        return channel in self.allowed_channels


class TemplateServiceStub(TemplateService):
    def __init__(self, rendered: dict[str, str]) -> None:
        self.rendered = rendered

    def render_template(
        self,
        event_name: str,
        channel: Channel,
        locale: Locale,
        variables: dict[str, Any],
    ) -> dict[str, str]:
        return self.rendered


def _configure_jwt(monkeypatch, secret: str = "jwt-test-secret") -> None:
    monkeypatch.setattr(jwt_auth.auth.config, "jwt_algorithm", "HS256")
    monkeypatch.setattr(jwt_auth.auth.config, "jwt_secret_key", secret)


def _jwt_headers(secret: str = "jwt-test-secret", user_id: str = "user-123") -> dict[str, str]:
    token = jwt.encode(
        {
            "user_id": user_id,
            "exp": datetime.now(UTC) + timedelta(minutes=5),
            "iat": datetime.now(UTC),
        },
        secret,
        algorithm="HS256",
    )
    return {"Authorization": f"Bearer {token}"}


def test_create_notification_applies_preference_locale_channels_and_contacts(monkeypatch):
    repo = InMemoryNotificationRepo()
    preference = UserPreference(
        user_id="u-1",
        enabled_channels=[Channel.EMAIL],
        locale=Locale.ES,
        email="pref@example.com",
        phone_e164="+18095551234",
    )
    preference_service = PreferenceServiceStub(preference=preference, allowed_channels={Channel.EMAIL})
    service = NotificationService(notification_repo=repo, preference_service=preference_service)

    monkeypatch.setattr("application.services.notification_service.redis_client.check_dedupe", lambda *_: False)

    notification = service.create_notification(
        {
            "event_id": "evt-1",
            "event_name": "order.paid",
            "source": "orders",
            "data": {"user_id": "u-1"},
            "meta": {"channel_preferences": ["email", "sms"]},
        }
    )

    assert notification is not None
    assert notification.locale == Locale.ES
    assert notification.channels == [Channel.EMAIL]
    assert notification.email == "pref@example.com"
    assert notification.phone_e164 == "+18095551234"


def test_create_notification_returns_none_when_preference_blocks_all_channels(monkeypatch):
    repo = InMemoryNotificationRepo()
    preference = UserPreference(
        user_id="u-2",
        enabled_channels=[Channel.EMAIL],
        locale=Locale.EN,
    )
    preference_service = PreferenceServiceStub(preference=preference, allowed_channels=set())
    service = NotificationService(notification_repo=repo, preference_service=preference_service)

    monkeypatch.setattr("application.services.notification_service.redis_client.check_dedupe", lambda *_: False)

    notification = service.create_notification(
        {
            "event_id": "evt-2",
            "event_name": "order.paid",
            "source": "orders",
            "data": {"user_id": "u-2"},
            "meta": {"channel_preferences": ["email"]},
        }
    )

    assert notification is None


def test_create_notification_returns_none_when_dedupe_exists_in_repo(monkeypatch):
    repo = InMemoryNotificationRepo()
    service = NotificationService(notification_repo=repo)

    monkeypatch.setattr("application.services.notification_service.redis_client.check_dedupe", lambda *_: False)

    first = service.create_notification(
        {
            "event_id": "evt-dedupe-1",
            "event_name": "order.paid",
            "source": "orders",
            "data": {"user_id": "u-dup"},
            "meta": {"dedupe_key": "dedupe-1", "channel_preferences": ["email"]},
        }
    )
    assert first is not None

    second = service.create_notification(
        {
            "event_id": "evt-dedupe-2",
            "event_name": "order.paid",
            "source": "orders",
            "data": {"user_id": "u-dup"},
            "meta": {"dedupe_key": "dedupe-1", "channel_preferences": ["email"]},
        }
    )

    assert second is None


def test_send_notification_renders_template_before_sending(monkeypatch):
    repo = InMemoryNotificationRepo()
    template_service = TemplateServiceStub(
        rendered={
            "subject": "Rendered Subject",
            "body_html": "<p>Rendered Body</p>",
            "body_text": "Rendered Body",
        }
    )
    service = NotificationService(notification_repo=repo, template_service=template_service)

    notification = Notification(
        user_id="u-3",
        email="user@example.com",
        event_id="evt-3",
        event_name="order.paid",
        event_source="orders",
        channels=[Channel.EMAIL],
        locale=Locale.EN,
        payload={"order_id": "ord-1"},
    )

    def fake_send_email(current_notification):
        assert current_notification.subject == "Rendered Subject"
        assert current_notification.body == "<p>Rendered Body</p>"
        current_notification.provider_used = "email_test"
        return True

    monkeypatch.setattr(service, "_send_email", fake_send_email)

    sent = service.send_notification(notification)

    assert sent is True
    assert notification.status == NotificationStatus.SENT
    assert notification.provider_used == "email_test"


def test_send_notification_keeps_sent_status_when_one_channel_fails(monkeypatch):
    repo = InMemoryNotificationRepo()
    service = NotificationService(notification_repo=repo)

    notification = Notification(
        user_id="u-5",
        email="user@example.com",
        phone_e164="+18095550001",
        event_id="evt-5",
        event_name="order.paid",
        event_source="orders",
        channels=[Channel.EMAIL, Channel.SMS],
        locale=Locale.EN,
    )

    def fake_send_email(current_notification):
        current_notification.provider_used = "email_test"
        return True

    def fake_send_sms(_current_notification):
        return False

    monkeypatch.setattr(service, "_send_email", fake_send_email)
    monkeypatch.setattr(service, "_send_sms", fake_send_sms)

    sent = service.send_notification(notification)

    assert sent is True
    assert notification.status == NotificationStatus.SENT
    assert notification.provider_used == "email_test"
    assert "sms" in (notification.error_message or "")


def test_webhook_returns_202_when_notification_is_skipped(monkeypatch):
    app = Flask(__name__)
    app.register_blueprint(routes_notifications.bp)
    client = app.test_client()

    monkeypatch.setattr(routes_notifications.settings, "ALLOWED_WEBHOOK_KEYS", "orders:key-1")
    monkeypatch.setattr(routes_notifications.notification_service, "create_notification", lambda *_: None)

    response = client.post(
        "/api/v1/webhooks/orders",
        json={"event_id": "evt-4", "event_name": "order.paid", "data": {"user_id": "u-4"}},
        headers={"X-API-Key": "key-1"},
    )

    assert response.status_code == 202
    data = response.get_json()
    assert data["status"] == "skipped"


def test_webhook_rejects_invalid_api_key(monkeypatch):
    app = Flask(__name__)
    app.register_blueprint(routes_notifications.bp)
    client = app.test_client()

    monkeypatch.setattr(routes_notifications.settings, "ALLOWED_WEBHOOK_KEYS", "orders:key-1")

    response = client.post(
        "/api/v1/webhooks/orders",
        json={"event_id": "evt-unauthorized", "event_name": "order.paid"},
        headers={"X-API-Key": "wrong-key"},
    )

    assert response.status_code == 401


def test_list_notifications_returns_400_for_invalid_status(monkeypatch):
    app = Flask(__name__)
    app.register_blueprint(routes_notifications.bp)
    client = app.test_client()

    _configure_jwt(monkeypatch)

    response = client.get(
        "/api/v1/notifications?status=not-a-real-status",
        headers=_jwt_headers(),
    )

    assert response.status_code == 400
    data = response.get_json()
    assert data["error"] == "Invalid status value"
    assert "pending" in data["valid_statuses"]


def test_list_notifications_returns_400_for_invalid_limit(monkeypatch):
    app = Flask(__name__)
    app.register_blueprint(routes_notifications.bp)
    client = app.test_client()

    _configure_jwt(monkeypatch)

    response = client.get(
        "/api/v1/notifications?limit=abc",
        headers=_jwt_headers(),
    )

    assert response.status_code == 400
    data = response.get_json()
    assert data["error"] == "Invalid limit: must be an integer"


def test_list_notifications_returns_400_for_negative_offset(monkeypatch):
    app = Flask(__name__)
    app.register_blueprint(routes_notifications.bp)
    client = app.test_client()

    _configure_jwt(monkeypatch)

    response = client.get(
        "/api/v1/notifications?offset=-1",
        headers=_jwt_headers(),
    )

    assert response.status_code == 400
    data = response.get_json()
    assert data["error"] == "Invalid offset: must be >= 0"


def test_list_notifications_requires_auth_when_missing_credentials(monkeypatch):
    app = Flask(__name__)
    app.register_blueprint(routes_notifications.bp)
    client = app.test_client()

    monkeypatch.setattr(jwt_auth.auth.config, "api_key", "test-key")
    monkeypatch.setattr(jwt_auth.auth.config, "environment", "production")

    response = client.get("/api/v1/notifications")

    assert response.status_code == 401
    data = response.get_json()
    assert data["error"] == "UNAUTHORIZED"


def test_list_notifications_rejects_api_key_for_user_endpoints(monkeypatch):
    app = Flask(__name__)
    app.register_blueprint(routes_notifications.bp)
    client = app.test_client()

    monkeypatch.setattr(routes_notifications.notification_repo, "find_all", lambda **kwargs: [])
    monkeypatch.setattr(routes_notifications.notification_repo, "count", lambda **kwargs: 0)

    response = client.get("/api/v1/notifications", headers={"X-API-Key": "test-key"})

    assert response.status_code == 401
    data = response.get_json()
    assert data["error"] == "UNAUTHORIZED"


def test_list_notifications_rejects_invalid_jwt(monkeypatch):
    app = Flask(__name__)
    app.register_blueprint(routes_notifications.bp)
    client = app.test_client()

    monkeypatch.setattr(jwt_auth.auth.config, "api_key", "test-key")
    monkeypatch.setattr(jwt_auth.auth.config, "environment", "production")

    response = client.get(
        "/api/v1/notifications",
        headers={"Authorization": "Bearer invalid.jwt.token"},
    )

    assert response.status_code == 401
    data = response.get_json()
    assert data["error"] == "UNAUTHORIZED"


def test_list_notifications_allows_valid_jwt(monkeypatch):
    app = Flask(__name__)
    app.register_blueprint(routes_notifications.bp)
    client = app.test_client()

    _configure_jwt(monkeypatch)
    monkeypatch.setattr(routes_notifications.notification_repo, "find_all", lambda **kwargs: [])
    monkeypatch.setattr(routes_notifications.notification_repo, "count", lambda **kwargs: 0)

    response = client.get(
        "/api/v1/notifications",
        headers=_jwt_headers(),
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data["total"] == 0
