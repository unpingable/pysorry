from __future__ import annotations

import functools
from dataclasses import dataclass
from datetime import date
from typing import Callable, NoReturn, TypeVar


class UnprovenObligation(AssertionError):
    """A declared obligation that has not been discharged."""


@dataclass(frozen=True)
class ObligationMetadata:
    reason: str
    issue: str | None = None
    owner: str | None = None
    expires: str | None = None
    basis: str | None = None


F = TypeVar("F", bound=Callable[..., object])


def _validate_expires(expires: str | None) -> date | None:
    if expires is None:
        return None
    try:
        return date.fromisoformat(expires)
    except (TypeError, ValueError) as exc:
        raise UnprovenObligation(
            f"sorry: invalid expires value {expires!r} (want YYYY-MM-DD)"
        ) from exc


def _render(
    reason: str,
    issue: str | None,
    owner: str | None,
    expires: str | None,
    basis: str | None,
    expired_on: date | None,
) -> str:
    parts: list[str] = [f"sorry: {reason}"]
    if issue is not None:
        parts.append(f"[{issue}]")
    if owner is not None:
        parts.append(f"owner={owner}")
    if expired_on is not None:
        parts.append(f"EXPIRED on {expired_on.isoformat()}")
    elif expires is not None:
        parts.append(f"expires={expires}")
    if basis is not None:
        parts.append(f"basis={basis}")
    return " ".join(parts)


def sorry(
    reason: str,
    *,
    issue: str | None = None,
    owner: str | None = None,
    expires: str | None = None,
    basis: str | None = None,
) -> NoReturn:
    expires_date = _validate_expires(expires)
    expired_on = expires_date if expires_date is not None and date.today() > expires_date else None
    raise UnprovenObligation(_render(reason, issue, owner, expires, basis, expired_on))


def unfinished(
    reason: str,
    *,
    issue: str | None = None,
    owner: str | None = None,
    expires: str | None = None,
    basis: str | None = None,
) -> Callable[[F], F]:
    _validate_expires(expires)

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: object, **kwargs: object) -> NoReturn:
            sorry(
                reason,
                issue=issue,
                owner=owner,
                expires=expires,
                basis=basis,
            )

        wrapper.__sorry_metadata__ = ObligationMetadata(  # type: ignore[attr-defined]
            reason=reason,
            issue=issue,
            owner=owner,
            expires=expires,
            basis=basis,
        )
        return wrapper  # type: ignore[return-value]

    return decorator
