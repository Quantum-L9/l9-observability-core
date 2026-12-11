from __future__ import annotations

from decimal import Decimal

import pytest

from l9_observability_core import MAX_JSON_SAFE_INTEGER, EventStatus, ExecutionSpan, SpanKind
from l9_observability_core.attributes import validate_attributes
from l9_observability_core.errors import ObservabilityError

from .helpers import LATER, NOW, execution, trace


def test_bounded_scalar_attributes() -> None:
    assert validate_attributes({"repo": "l9", "attempt": 2, "cached": True})["attempt"] == 2


def test_attribute_iteration_is_deterministic() -> None:
    attributes = validate_attributes({"z": 1, "a": 2, "m": 3})
    assert list(attributes) == ["a", "m", "z"]


def test_sensitive_attribute_key_rejected() -> None:
    with pytest.raises(ObservabilityError):
        validate_attributes({"api_key": "nope"})


def test_nested_attribute_rejected() -> None:
    with pytest.raises(ObservabilityError):
        validate_attributes({"payload": {"x": 1}})


def test_unsafe_integer_attribute_rejected() -> None:
    with pytest.raises(ObservabilityError):
        validate_attributes({"count": MAX_JSON_SAFE_INTEGER + 1})


def test_event_attributes_are_defensively_copied_and_immutable() -> None:
    source = {"repo": "l9"}
    event = ExecutionSpan(
        event_id="evt-immutable",
        occurred_at=LATER,
        trace=trace(),
        execution=execution(),
        attributes=source,
        started_at=NOW,
        completed_at=LATER,
        duration_ms=1000,
        span_kind=SpanKind.INTERNAL,
        status=EventStatus.COMPLETED,
    )
    source["repo"] = "changed"
    assert event.attributes["repo"] == "l9"
    with pytest.raises(TypeError):
        event.attributes["repo"] = "mutated"  # type: ignore[index]


def _span_with_attributes(attributes: object) -> ExecutionSpan:
    return ExecutionSpan(
        event_id="evt-coercion",
        occurred_at=LATER,
        trace=trace(),
        execution=execution(),
        attributes=attributes,
        started_at=NOW,
        completed_at=LATER,
        duration_ms=1000,
        span_kind=SpanKind.INTERNAL,
        status=EventStatus.COMPLETED,
    )


# R-HOBS-F1: the event model validated attributes only after Pydantic's lax
# str|int|bool union had run, so a whole-valued float or a Decimal was silently
# rewritten to an int and recorded as if the producer had sent an integer.
# validate_attributes rejects both, and canonical payloads forbid floats.
@pytest.mark.parametrize("value", [1.0, 0.0, -2.0, Decimal("3")], ids=repr)
def test_event_attributes_reject_non_integer_numbers_instead_of_coercing(value: object) -> None:
    with pytest.raises(ValueError):
        _span_with_attributes({"count": value})


def test_event_attributes_keep_producer_scalars_exactly() -> None:
    span = _span_with_attributes({"count": 1, "cached": True, "repo": "1"})
    assert dict(span.attributes) == {"cached": True, "count": 1, "repo": "1"}
    assert type(span.attributes["count"]) is int
    assert type(span.attributes["cached"]) is bool
    assert type(span.attributes["repo"]) is str


def test_event_attributes_reject_non_mapping_input() -> None:
    with pytest.raises(ValueError):
        _span_with_attributes([("count", 1)])
