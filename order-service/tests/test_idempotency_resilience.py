"""Resilience tests for order idempotency behavior."""

from __future__ import annotations

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from application.idempotency import IdempotencyService
from infrastructure.models import Base, IdempotencyKeyModel


@pytest.fixture
def db_session() -> Session:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    session_local = sessionmaker(bind=engine, autocommit=False, autoflush=True)
    session = session_local()
    try:
        yield session
    finally:
        session.close()


def test_save_response_is_noop_when_key_was_already_persisted_for_same_scope(db_session: Session) -> None:
    service = IdempotencyService(db_session)

    service.save_response(
        idempotency_key="idem-1",
        method="POST",
        path="/api/v1/orders",
        status=201,
        body={"id": "ord-1"},
    )
    service.save_response(
        idempotency_key="idem-1",
        method="POST",
        path="/api/v1/orders",
        status=201,
        body={"id": "ord-1"},
    )

    assert db_session.query(IdempotencyKeyModel).count() == 1


def test_save_response_rejects_same_key_for_different_scope(db_session: Session) -> None:
    service = IdempotencyService(db_session)

    service.save_response(
        idempotency_key="idem-2",
        method="POST",
        path="/api/v1/orders",
        status=201,
        body={"id": "ord-2"},
    )

    with pytest.raises(ValueError):
        service.save_response(
            idempotency_key="idem-2",
            method="POST",
            path="/api/v1/orders/ord-2/pay",
            status=200,
            body={"id": "ord-2", "status": "PAID"},
        )
