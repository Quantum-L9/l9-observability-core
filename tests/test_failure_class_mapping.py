"""The failure-class mapping declaration (ADR-0001) is a closed, producer-facing contract.

Producers vendor ``failure-class-mapping.schema.json`` and ``definitions.schema.json``
pinned by digest and validate their own mapping against it. These tests prove the
schema accepts a well-formed declaration and refuses the shapes that would let a
producer keep a private taxonomy in disguise.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError as JsonSchemaValidationError
from referencing import Registry, Resource

from l9_observability_core import FailureClass

SCHEMA_DIR = Path(__file__).resolve().parents[1] / "schemas" / "v1"
BASE = "urn:quantum-l9:observability:v1:"
MAPPING_SCHEMA = "failure-class-mapping.schema.json"


def _validator() -> Draft202012Validator:
    resources = []
    for path in SCHEMA_DIR.glob("*.json"):
        schema = json.loads(path.read_text())
        resources.append((schema["$id"], Resource.from_contents(schema)))
    schema = json.loads((SCHEMA_DIR / MAPPING_SCHEMA).read_text())
    return Draft202012Validator(schema, registry=Registry().with_resources(resources))


VALID: dict[str, object] = {
    "schema": "l9.observability.failure-class-mapping.v1",
    "producer": "Quantum-L9/l9-ci-sdk",
    "source_taxonomy": "l9_ci.contracts.failure.ProviderFailureType",
    "mappings": [
        {"source_value": "timeout", "failure_class": "timeout"},
        {
            "source_value": "report_malformed",
            "failure_class": "data",
            "rationale": "the provider ran but its report could not be parsed",
        },
    ],
}


def test_mapping_schema_is_a_local_urn() -> None:
    schema = json.loads((SCHEMA_DIR / MAPPING_SCHEMA).read_text())
    assert schema["$id"] == BASE + "failure-class-mapping"


def test_mapping_is_not_an_observation_event() -> None:
    union = json.loads((SCHEMA_DIR / "observability-event.schema.json").read_text())
    refs = {entry["$ref"] for entry in union["oneOf"]}
    assert BASE + "failure-class-mapping" not in refs


def test_valid_mapping_declaration_is_accepted() -> None:
    _validator().validate(VALID)


def test_targets_are_exactly_the_failure_class_vocabulary() -> None:
    validator = _validator()
    for member in FailureClass:
        document = copy.deepcopy(VALID)
        document["mappings"] = [{"source_value": "x", "failure_class": member.value}]
        validator.validate(document)


@pytest.mark.parametrize(
    "mutate",
    [
        pytest.param(
            lambda d: d.__setitem__("schema", "l9.observability.failure-event.v1"), id="schema"
        ),
        pytest.param(lambda d: d.pop("producer"), id="missing-producer"),
        pytest.param(lambda d: d.pop("source_taxonomy"), id="missing-taxonomy"),
        pytest.param(lambda d: d.__setitem__("mappings", []), id="empty-mappings"),
        pytest.param(lambda d: d.__setitem__("extra", True), id="additional-property"),
        pytest.param(
            lambda d: d["mappings"].append({"source_value": "x", "failure_class": "flaky"}),
            id="target-outside-vocabulary",
        ),
        pytest.param(
            lambda d: d["mappings"].append({"source_value": "x"}),
            id="missing-target",
        ),
        pytest.param(
            lambda d: d["mappings"].append(
                {"source_value": "x", "failure_class": "tool", "confidence": 0.5}
            ),
            id="entry-additional-property",
        ),
        pytest.param(
            lambda d: d["mappings"].append(copy.deepcopy(d["mappings"][0])),
            id="duplicate-entry",
        ),
    ],
)
def test_malformed_declarations_are_refused(mutate: object) -> None:
    document = copy.deepcopy(VALID)
    mutate(document)  # type: ignore[operator]
    with pytest.raises(JsonSchemaValidationError):
        _validator().validate(document)
