"""Load validation for checkout/payment/notification critical paths.

Run explicitly with runtime services up:
    MONOLITH_LOAD=1 pytest tests/load/test_monolith_load_resilience.py -q -m load
"""

from __future__ import annotations

import json
import os
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

import pytest
import requests


BASE_URL = os.getenv("MONOLITH_BASE_URL", "http://127.0.0.1:5000").rstrip("/")
RUN_LOAD = os.getenv("MONOLITH_LOAD", "0") == "1"
TIMEOUT = float(os.getenv("MONOLITH_LOAD_TIMEOUT", "10"))
CONCURRENCY = max(1, int(os.getenv("MONOLITH_LOAD_CONCURRENCY", "6")))
ITERATIONS = max(1, int(os.getenv("MONOLITH_LOAD_ITERATIONS", "8")))
MAX_ERROR_RATE = float(os.getenv("MONOLITH_LOAD_MAX_ERROR_RATE", "0.05"))
MAX_P95_CHECKOUT_MS = float(os.getenv("MONOLITH_LOAD_MAX_P95_MS_CHECKOUT", "2500"))
MAX_P95_PAYMENT_MS = float(os.getenv("MONOLITH_LOAD_MAX_P95_MS_PAYMENT", "3500"))
MAX_P95_NOTIFICATION_MS = float(os.getenv("MONOLITH_LOAD_MAX_P95_MS_NOTIFICATION", "1500"))
WEBHOOK_API_KEY = os.getenv("MONOLITH_NOTIFICATION_WEBHOOK_KEY", "dev-monolith-webhook-key")
REPORT_PATH = Path(
    os.getenv(
        "MONOLITH_LOAD_REPORT",
        str(Path(__file__).resolve().parent / "reports" / "monolith_load_report.json"),
    )
)

pytestmark = [
    pytest.mark.load,
    pytest.mark.skipif(not RUN_LOAD, reason="Set MONOLITH_LOAD=1 to run load checks"),
]


@dataclass
class LoadReport:
    name: str
    concurrency: int
    iterations: int
    total_ops: int
    duration_seconds: float
    throughput_ops_per_s: float
    success_count: int
    error_count: int
    error_rate: float
    min_ms: float
    max_ms: float
    p50_ms: float
    p95_ms: float
    p99_ms: float
    errors_sample: List[str]
    metrics_before: Dict[str, float]
    metrics_after: Dict[str, float]


def _url(path: str) -> str:
    return f"{BASE_URL}{path}"


def _request(method: str, path: str, **kwargs: Any) -> requests.Response:
    req_timeout = kwargs.pop("timeout", TIMEOUT)
    return requests.request(method=method, url=_url(path), timeout=req_timeout, **kwargs)


def _auth_headers(token: str, extra: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    headers: Dict[str, str] = {"Authorization": f"Bearer {token}"}
    if extra:
        headers.update(extra)
    return headers


def _percentile(values: List[float], percentile: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    rank = max(0.0, min(1.0, percentile / 100.0)) * (len(ordered) - 1)
    lower = int(rank)
    upper = min(lower + 1, len(ordered) - 1)
    weight = rank - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def _parse_prometheus_metrics(raw: str, wanted_names: List[str]) -> Dict[str, float]:
    wanted = set(wanted_names)
    parsed: Dict[str, float] = {name: 0.0 for name in wanted}

    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        metric_token = parts[0]
        metric_name = metric_token.split("{", 1)[0]
        if metric_name not in wanted:
            continue
        try:
            parsed[metric_name] += float(parts[1])
        except ValueError:
            continue

    return parsed


def _snapshot_metrics() -> Dict[str, float]:
    metrics: Dict[str, float] = {}
    probes = [
        (
            "/payments/metrics",
            ["payment_total", "payment_pending_total", "payment_approved_total"],
        ),
        (
            "/notifications/api/v1/metrics",
            ["notifications_total", "notifications_by_channel_total", "notifications_sent_total"],
        ),
    ]
    for path, names in probes:
        try:
            response = _request("GET", path)
            if response.status_code == 200:
                snapshot = _parse_prometheus_metrics(response.text, names)
                for key, value in snapshot.items():
                    metrics[f"{path}:{key}"] = value
        except requests.RequestException:
            # Metrics endpoint can be unavailable in some local compositions.
            continue
    return metrics


def _register_and_login() -> Dict[str, Any]:
    email = f"load_{uuid.uuid4().hex[:10]}@example.com"
    password = "Sup3rSecurePass!"

    payload = {
        "email": email,
        "password": password,
        "username": f"load_{uuid.uuid4().hex[:8]}",
        "first_name": "Load",
        "last_name": "Runner",
    }

    register = _request("POST", "/auth/auth/register", json=payload)
    assert register.status_code in (201, 409), register.text

    login = _request("POST", "/auth/auth/login", json={"email": email, "password": password})
    assert login.status_code == 200, login.text
    body = login.json()
    assert body.get("access_token")
    return body


def _run_load(
    name: str,
    operation: Callable[[int, int], None],
    *,
    concurrency: int = CONCURRENCY,
    iterations: int = ITERATIONS,
) -> LoadReport:
    latencies_ms: List[float] = []
    errors: List[str] = []
    metrics_before = _snapshot_metrics()
    start = time.perf_counter()

    def _task(worker_id: int, iteration: int) -> None:
        op_start = time.perf_counter()
        try:
            operation(worker_id, iteration)
        except Exception as exc:
            errors.append(f"w{worker_id}/i{iteration}: {exc}")
        finally:
            latencies_ms.append((time.perf_counter() - op_start) * 1000.0)

    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = []
        for worker_id in range(concurrency):
            for iteration in range(iterations):
                futures.append(executor.submit(_task, worker_id, iteration))
        for future in futures:
            future.result()

    duration_seconds = max(0.001, time.perf_counter() - start)
    total_ops = concurrency * iterations
    error_count = len(errors)
    success_count = total_ops - error_count
    report = LoadReport(
        name=name,
        concurrency=concurrency,
        iterations=iterations,
        total_ops=total_ops,
        duration_seconds=duration_seconds,
        throughput_ops_per_s=total_ops / duration_seconds,
        success_count=success_count,
        error_count=error_count,
        error_rate=error_count / total_ops,
        min_ms=min(latencies_ms) if latencies_ms else 0.0,
        max_ms=max(latencies_ms) if latencies_ms else 0.0,
        p50_ms=_percentile(latencies_ms, 50),
        p95_ms=_percentile(latencies_ms, 95),
        p99_ms=_percentile(latencies_ms, 99),
        errors_sample=errors[:10],
        metrics_before=metrics_before,
        metrics_after=_snapshot_metrics(),
    )
    return report


@pytest.fixture(scope="module", autouse=True)
def ensure_monolith_up() -> None:
    try:
        response = _request("GET", "/health")
    except requests.RequestException as exc:
        pytest.skip(f"Monolith not reachable at {BASE_URL}: {exc}")
    if response.status_code >= 500:
        pytest.skip(f"Monolith not healthy before load run: {response.status_code} -> {response.text}")


@pytest.fixture(scope="module")
def auth_context() -> Dict[str, str]:
    session = _register_and_login()
    user = session.get("user", {}) or {}
    return {
        "token": str(session["access_token"]),
        "user_id": str(user.get("id", "load-user")),
        "email": str(user.get("email", "load@example.com")),
    }


@pytest.fixture(scope="module")
def load_reports() -> Dict[str, LoadReport]:
    return {}


def test_load_checkout(auth_context: Dict[str, str], load_reports: Dict[str, LoadReport]) -> None:
    token = auth_context["token"]

    def _op(worker_id: int, iteration: int) -> None:
        create_cart = _request(
            "POST",
            "/cart/api/v1/carts",
            headers=_auth_headers(token),
            json={},
        )
        if create_cart.status_code != 201:
            raise RuntimeError(f"create_cart={create_cart.status_code}: {create_cart.text}")
        cart_id = str(create_cart.json()["id"])

        add_item = _request(
            "POST",
            f"/cart/api/v1/carts/{cart_id}/items",
            headers=_auth_headers(token),
            json={
                "sku": f"LOAD-CHK-{worker_id}-{iteration}",
                "name": "Load Item",
                "qty": 1,
                "unit_price": "9.99",
            },
        )
        if add_item.status_code != 200:
            raise RuntimeError(f"add_item={add_item.status_code}: {add_item.text}")

        checkout = _request(
            "POST",
            f"/cart/api/v1/carts/{cart_id}/checkout",
            headers=_auth_headers(token),
            json={},
        )
        if checkout.status_code != 200:
            raise RuntimeError(f"checkout={checkout.status_code}: {checkout.text}")

    report = _run_load("checkout", _op)
    load_reports["checkout"] = report
    assert report.error_rate <= MAX_ERROR_RATE, asdict(report)
    assert report.p95_ms <= MAX_P95_CHECKOUT_MS, asdict(report)


def test_load_payment_create(auth_context: Dict[str, str], load_reports: Dict[str, LoadReport]) -> None:
    token = auth_context["token"]
    user_id = auth_context["user_id"]
    email = auth_context["email"]

    def _op(worker_id: int, iteration: int) -> None:
        sku = f"LOAD-PAY-{worker_id}-{iteration}"
        create_order = _request(
            "POST",
            "/orders/api/v1/orders",
            headers=_auth_headers(
                token,
                {"Idempotency-Key": f"load-order-{worker_id}-{iteration}-{uuid.uuid4().hex[:8]}"},
            ),
            json={
                "customer": {"email": email, "name": "Load Runner"},
                "items": [{"sku": sku, "name": "Load Item", "quantity": 1, "unitPrice": 19.99}],
                "shippingAddress": {
                    "street": "Load St 1",
                    "city": "Santo Domingo",
                    "state": "DN",
                    "zipCode": "10101",
                    "country": "DO",
                    "phone": "8090000000",
                },
                "billingAddress": {
                    "street": "Load St 1",
                    "city": "Santo Domingo",
                    "state": "DN",
                    "zipCode": "10101",
                    "country": "DO",
                    "phone": "8090000000",
                },
                "paymentMethod": "card",
            },
        )
        if create_order.status_code != 201:
            raise RuntimeError(f"create_order={create_order.status_code}: {create_order.text}")
        order_id = str(create_order.json()["id"])

        create_payment = _request(
            "POST",
            "/payments/api/payments/create",
            headers=_auth_headers(
                token,
                {"Idempotency-Key": f"load-payment-{worker_id}-{iteration}-{uuid.uuid4().hex[:8]}"},
            ),
            json={
                "user_id": user_id,
                "order_id": order_id,
                "amount": 19.99,
                "currency": "USD",
                "gateway": "STRIPE",
                "customer_email": email,
                "payment_method_token": "tok_load_ok",
            },
        )
        if create_payment.status_code != 201:
            raise RuntimeError(
                f"create_payment={create_payment.status_code}: {create_payment.text}"
            )

    report = _run_load("payment_create", _op)
    load_reports["payment_create"] = report
    assert report.error_rate <= MAX_ERROR_RATE, asdict(report)
    assert report.p95_ms <= MAX_P95_PAYMENT_MS, asdict(report)


def test_load_notification_webhook(load_reports: Dict[str, LoadReport]) -> None:
    probe = _request(
        "POST",
        "/notifications/api/v1/webhooks/payments",
        headers={"X-API-Key": WEBHOOK_API_KEY},
        json={
            "event_id": f"probe:{uuid.uuid4().hex[:8]}",
            "event_name": "payment.approved",
            "source": "payments",
            "data": {"payment_id": "probe", "user_id": "probe", "order_id": "probe", "amount": 1.0},
            "meta": {"dedupe_key": f"probe:{uuid.uuid4().hex[:8]}", "channel_preferences": ["email"]},
        },
    )
    if probe.status_code in (401, 403):
        pytest.skip(
            "Notification webhook key rejected. Set MONOLITH_NOTIFICATION_WEBHOOK_KEY for load tests."
        )

    def _op(worker_id: int, iteration: int) -> None:
        event_id = f"load:notif:{worker_id}:{iteration}:{uuid.uuid4().hex[:8]}"
        response = _request(
            "POST",
            "/notifications/api/v1/webhooks/payments",
            headers={"X-API-Key": WEBHOOK_API_KEY},
            json={
                "event_id": event_id,
                "event_name": "payment.approved",
                "source": "payments",
                "data": {
                    "payment_id": f"p-{worker_id}-{iteration}",
                    "user_id": f"u-{worker_id}",
                    "order_id": f"o-{worker_id}-{iteration}",
                    "amount": 19.99,
                    "currency": "USD",
                },
                "meta": {
                    "dedupe_key": event_id,
                    "channel_preferences": ["email"],
                },
            },
        )
        if response.status_code not in (200, 201, 202):
            raise RuntimeError(f"webhook={response.status_code}: {response.text}")

    report = _run_load("notification_webhook", _op)
    load_reports["notification_webhook"] = report
    assert report.error_rate <= MAX_ERROR_RATE, asdict(report)
    assert report.p95_ms <= MAX_P95_NOTIFICATION_MS, asdict(report)


def test_write_load_report(load_reports: Dict[str, LoadReport]) -> None:
    assert load_reports, "No load reports were generated"
    payload = {
        "base_url": BASE_URL,
        "generated_at_unix": time.time(),
        "reports": {name: asdict(report) for name, report in load_reports.items()},
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    assert REPORT_PATH.exists()
