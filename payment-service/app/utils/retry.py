"""Local retry helpers for payment-service runtime integrations."""

from __future__ import annotations

import random
import time
from dataclasses import dataclass
from typing import Callable, TypeVar


T = TypeVar("T")


@dataclass(frozen=True)
class RetryPolicy:
    attempts: int = 3
    base_delay_seconds: float = 0.2
    max_delay_seconds: float = 2.0
    jitter: bool = True


def retry_with_backoff(
    operation: Callable[[], T],
    *,
    policy: RetryPolicy,
    should_retry: Callable[[Exception], bool],
    sleep: Callable[[float], None] = time.sleep,
) -> T:
    attempts = max(1, policy.attempts)
    base_delay = max(0.0, policy.base_delay_seconds)
    max_delay = max(base_delay, policy.max_delay_seconds)

    for attempt in range(1, attempts + 1):
        try:
            return operation()
        except Exception as exc:
            if attempt >= attempts or not should_retry(exc):
                raise

            delay = min(max_delay, base_delay * (2 ** (attempt - 1)))
            if policy.jitter and delay > 0:
                delay = random.uniform(delay * 0.8, delay * 1.2)
            sleep(max(0.0, delay))

    raise RuntimeError("retry_with_backoff exhausted unexpectedly")
