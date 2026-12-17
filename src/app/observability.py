"""Request logs and counters for a single event loop."""

import json
import sys
from collections import Counter, deque
from datetime import UTC, datetime
from time import perf_counter
from uuid import uuid4

from fastapi import Request, Response

statuses: Counter[int] = Counter()
durations: deque[float] = deque(maxlen=10000)


def emit(event: str, level: str = "info", **fields: object) -> None:
    record = dict(ts=datetime.now(UTC).isoformat(), level=level, event=event, **fields)
    sys.stdout.write(json.dumps(record) + "\n")
    sys.stdout.flush()


async def observe(request: Request, call_next) -> Response:
    request.state.request_id = uuid4().hex
    start = perf_counter()

    def record(status: int, **details: str) -> None:
        elapsed = round((perf_counter() - start) * 1000, 3)
        statuses[status] += 1
        durations.append(elapsed)
        emit(
            "request",
            "error" if status >= 500 else "warning" if status >= 400 else "info",
            request_id=request.state.request_id,
            method=request.method,
            path=request.url.path,
            status=status,
            duration_ms=elapsed,
            **details,
        )

    try:
        response = await call_next(request)
    except Exception as exc:
        record(500, exception=type(exc).__name__)
        raise
    record(response.status_code)
    response.headers["X-Request-ID"] = request.state.request_id
    return response


async def metrics() -> dict:
    ordered = sorted(durations)
    return {
        "requests_total": statuses.total(),
        "errors_total": sum(count for code, count in statuses.items() if code >= 500),
        "status_codes": dict(statuses),
        "duration_ms_p95": ordered[round(0.95 * (len(ordered) - 1))] if ordered else 0,
    }
