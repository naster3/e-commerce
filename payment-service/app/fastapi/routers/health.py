"""Health and metrics routes for native FastAPI payment service."""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy import text

from ...infrastructure.gateways import GatewayFactory
from ...config import settings
from ...models import Payment, PaymentStatus
from ..dependencies import get_db


router = APIRouter(tags=["payment-health"])


@router.get("/health")
async def health_check():
    db = next(get_db())
    try:
        db.execute(text("SELECT 1"))
        available_gateways = GatewayFactory.get_available_gateways()
        return {
            "status": "healthy",
            "version": settings.APP_VERSION,
            "timestamp": datetime.now(UTC).isoformat(),
            "services": {"database": "up", "gateways": available_gateways},
        }
    except Exception:
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": "dependency_check_failed",
                "timestamp": datetime.now(UTC).isoformat(),
            },
        )
    finally:
        db.close()


@router.get("/ready")
async def readiness_check():
    db = next(get_db())
    try:
        db.execute(text("SELECT 1"))
        available_gateways = GatewayFactory.get_available_gateways()
        if not available_gateways:
            return JSONResponse(status_code=503, content={"status": "not_ready", "reason": "No payment gateways configured"})
        return {"status": "ready", "timestamp": datetime.now(UTC).isoformat()}
    except Exception:
        return JSONResponse(status_code=503, content={"status": "not_ready", "error": "dependency_check_failed"})
    finally:
        db.close()


@router.get("/metrics")
async def metrics():
    db = next(get_db())
    try:
        total_payments = db.query(Payment).count()
        approved_payments = db.query(Payment).filter(Payment.status == PaymentStatus.APPROVED).count()
        pending_payments = db.query(Payment).filter(Payment.status == PaymentStatus.PENDING).count()
        declined_payments = db.query(Payment).filter(Payment.status == PaymentStatus.DECLINED).count()
        metrics_text = f"""# HELP payment_total Total number of payments
# TYPE payment_total counter
payment_total {total_payments}

# HELP payment_approved_total Total approved payments
# TYPE payment_approved_total counter
payment_approved_total {approved_payments}

# HELP payment_pending_total Total pending payments
# TYPE payment_pending_total gauge
payment_pending_total {pending_payments}

# HELP payment_declined_total Total declined payments
# TYPE payment_declined_total counter
payment_declined_total {declined_payments}
"""
        return PlainTextResponse(metrics_text, status_code=200)
    except Exception:
        return PlainTextResponse("# Error obtaining metrics\n", status_code=500)
    finally:
        db.close()
