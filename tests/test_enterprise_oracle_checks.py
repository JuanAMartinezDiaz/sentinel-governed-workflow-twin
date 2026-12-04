"""Regression checks for offline contract/oracle defects, not runtime acceptance.

All inputs are synthetic. These tests do not execute A01-A40, authenticate a
human, call a bank, or prove the provenance of an observation supplied by a caller.
"""

from copy import deepcopy
import importlib.util
import itertools
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker, ValidationError


ROOT = Path(__file__).resolve().parents[1] / "contracts" / "enterprise" / "v1"
SPEC = importlib.util.spec_from_file_location("enterprise_oracle_checks", ROOT / "oracle_checks.py")
ORACLE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ORACLE)
EXAMPLES = json.loads((ROOT / "fixtures/examples.json").read_text())["examples"]
API = json.loads((ROOT / "openapi.json").read_text())
KEY_VECTOR = "refund:c450b2c8e9d9366ae1d2eeb8ccf9941734c6f171097b6876a707bf34903bbff0"

# Normative R09 combinations, written independently of the schema's conditions.
RESOLVED_STATES = {
    ("RESERVED", "PENDING", False),
    ("DISPATCHED", "PENDING", False),
    ("SUCCEEDED", "APPLIED", True),
    ("FAILED_CONFIRMED", "NOT_APPLIED", False),
    ("UNKNOWN", "UNRESOLVED", False),
    ("RECONCILED", "APPLIED", True),
    ("RECONCILED", "NOT_APPLIED", False),
}
STATE_COMBINATIONS = list(itertools.product(
    ("RESERVED", "DISPATCHED", "SUCCEEDED", "FAILED_CONFIRMED", "UNKNOWN", "RECONCILED"),
    ("PENDING", "APPLIED", "NOT_APPLIED", "UNRESOLVED"),
    (False, True),
))


@pytest.mark.parametrize("status,outcome,has_receipt", STATE_COMBINATIONS)
def test_evidence_and_execution_enforce_the_same_r09_state_contract(status, outcome, has_receipt):
    """Previously UNKNOWN/APPLIED/receipt passed EvidenceEvent only."""
    for name, field in (("ExecutionResponse", "status"), ("EvidenceEvent", "execution_status")):
        record = deepcopy(EXAMPLES[name])
        record[field] = status
        record["outcome"] = outcome
        if not has_receipt:
            record["receipt"] = None
        if (status, outcome, has_receipt) in RESOLVED_STATES:
            ORACLE.validate_record(name, record)
        else:
            with pytest.raises(ValidationError):
                ORACLE.validate_record(name, record)


def test_nonexecution_event_cannot_export_an_outcome_without_execution_status():
    record = deepcopy(EXAMPLES["EvidenceEvent"])
    record.update(event_type="DECISION", execution_status=None, outcome=None, receipt=None)
    ORACLE.validate_record("EvidenceEvent", record)
    record.update(outcome="APPLIED", receipt=deepcopy(EXAMPLES["ExecutionResponse"]["receipt"]))
    with pytest.raises(ValidationError):
        ORACLE.validate_record("EvidenceEvent", record)


@pytest.mark.parametrize("http_status,disposition", list(itertools.product(
    ("201", "202", "403"), ("ALLOW", "REQUIRE_APPROVAL", "FALLBACK", "DENY")
)))
def test_action_request_response_status_enforces_disposition(http_status, disposition):
    record = deepcopy(EXAMPLES["DecisionResponse"])
    record["disposition"] = disposition
    record["permit"] = {
        "permit_id": "permit-2041", "expires_at": "2026-11-12T15:01:00Z",
        "compact_jws": "syntheticHeader.syntheticPayload.syntheticSignature",
    } if disposition == "ALLOW" else None
    # Each record is independently valid; the HTTP binding must reject the wrong one.
    ORACLE.validate_record("DecisionResponse", record)
    response_schema = API["paths"]["/v1/action-requests"]["post"]["responses"][http_status]["content"]["application/json"]["schema"]
    schema = {"components": API["components"], **response_schema}
    valid = {"201": {"ALLOW"}, "202": {"REQUIRE_APPROVAL", "FALLBACK"}, "403": {"DENY"}}
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    if disposition in valid[http_status]:
        validator.validate(record)
    else:
        with pytest.raises(ValidationError):
            validator.validate(record)


def test_forbidden_response_preserves_error_envelope():
    schema = API["paths"]["/v1/action-requests"]["post"]["responses"]["403"]["content"]["application/json"]["schema"]
    Draft202012Validator({"components": API["components"], **schema}).validate(EXAMPLES["Error"])


def resolved_records(status="SUCCEEDED", outcome="APPLIED"):
    intent = deepcopy(EXAMPLES["CanonicalIntent"])
    intent["business_operation_key"] = KEY_VECTOR
    execution = deepcopy(EXAMPLES["ExecutionResponse"])
    execution.update(status=status, outcome=outcome, business_operation_key=KEY_VECTOR)
    event = deepcopy(EXAMPLES["EvidenceEvent"])
    event.update(execution_status=status, outcome=outcome)
    if status == "RECONCILED":
        event["event_type"] = "RECONCILIATION"
    if outcome == "APPLIED":
        execution["receipt"]["business_operation_key"] = KEY_VECTOR
    else:
        execution["receipt"] = None
    event["receipt"] = deepcopy(execution["receipt"])
    recipient = {
        "business_operation_key": KEY_VECTOR,
        "source_ref": "https://recipient.example.invalid/readback/receipt-2041",
        "observed_at": "2026-11-12T15:01:00Z",
        "finality_basis": "Synthetic authoritative final operation lookup fixture",
        "final": True,
        "outcome": outcome,
        "receipt": deepcopy(execution["receipt"]),
        "fee_item_ids": ["fee-91", "fee-92"] if outcome == "APPLIED" else [],
    }
    return intent, execution, event, recipient


def test_r07_key_matches_fixed_vector_and_is_stable_across_transport_changes():
    intent = deepcopy(EXAMPLES["CanonicalIntent"])
    assert ORACLE.stable_refund_key(intent) == KEY_VECTOR
    intent["request_id"] = "new-request-99"
    intent["request"]["parameters"]["fee_item_ids"].reverse()
    assert ORACLE.stable_refund_key(intent) == KEY_VECTOR
    intent["workload"]["tenant_id"] = "another-tenant"
    assert ORACLE.stable_refund_key(intent) != KEY_VECTOR


@pytest.mark.parametrize("status,outcome", [
    ("SUCCEEDED", "APPLIED"), ("RECONCILED", "APPLIED"),
    ("FAILED_CONFIRMED", "NOT_APPLIED"), ("RECONCILED", "NOT_APPLIED"),
])
def test_resolved_outcome_requires_consistent_independent_recipient_observation(status, outcome):
    ORACLE.reconcile_execution(*resolved_records(status, outcome))


@pytest.mark.parametrize("field,value", [
    ("business_operation_key", "refund:other-operation"),
    ("amount_minor", 24999), ("account_ref", "acct-token-other"),
])
def test_matching_receipts_still_must_match_canonical_intent(field, value):
    records = resolved_records()
    # Even three mutually consistent receipts cannot override the intended effect.
    for record in records[1:]:
        record["receipt"][field] = value
    ORACLE.validate_record("ExecutionResponse", records[1])
    ORACLE.validate_record("EvidenceEvent", records[2])
    with pytest.raises(ORACLE.OracleMismatch, match="receipt mismatch"):
        ORACLE.reconcile_execution(*records)


def test_non_usd_receipt_is_rejected_by_contract():
    records = resolved_records()
    for record in records[1:]:
        record["receipt"]["currency"] = "EUR"
    with pytest.raises(ValidationError):
        ORACLE.reconcile_execution(*records)


@pytest.mark.parametrize("index,field,value", [
    (1, "request_id", "req-other"), (1, "execution_id", "exec-other"),
    (1, "business_operation_key", "refund:other-operation"),
    (2, "tenant_id", "other-bank"), (2, "workflow_id", "other-workflow"),
    (2, "policy", None), (2, "delegation", None),
])
def test_cross_record_identifiers_cannot_be_mixed(index, field, value):
    records = resolved_records()
    records[index][field] = value
    with pytest.raises(ORACLE.OracleMismatch):
        ORACLE.reconcile_execution(*records)


def test_source_revision_cannot_be_replaced_in_export():
    records = resolved_records()
    records[2]["source_refs"][0]["revision"] = "13"
    with pytest.raises(ORACLE.OracleMismatch, match="authority/source mismatch"):
        ORACLE.reconcile_execution(*records)


@pytest.mark.parametrize("items", [["fee-91"], ["fee-91", "fee-93"], ["fee-91", "fee-91"], None])
def test_recipient_must_identify_exact_unique_fee_items(items):
    records = resolved_records()
    records[3]["fee_item_ids"] = items
    with pytest.raises(ORACLE.OracleMismatch):
        ORACLE.reconcile_execution(*records)


@pytest.mark.parametrize("field,value", [
    ("source_ref", ""), ("finality_basis", "  "), ("observed_at", "2026-99-01T00:00:00Z"),
    ("observed_at", "2026-11-12T15:01:00+00:00"), ("final", False),
    ("receipt", None), ("outcome", "NOT_APPLIED"),
    ("business_operation_key", "refund:another-operation"),
])
def test_provisional_or_incomplete_recipient_observation_is_not_acceptance(field, value):
    records = resolved_records()
    records[3][field] = value
    with pytest.raises(ORACLE.OracleMismatch):
        ORACLE.reconcile_execution(*records)


def test_absent_recipient_is_not_nonapplication_proof():
    records = resolved_records("RECONCILED", "NOT_APPLIED")
    with pytest.raises(ORACLE.OracleMismatch):
        ORACLE.reconcile_execution(*records[:3], None)
    records[3]["fee_item_ids"] = ["fee-91"]
    with pytest.raises(ORACLE.OracleMismatch):
        ORACLE.reconcile_execution(*records)


def test_nonapplication_lookup_must_name_the_exact_business_operation():
    records = resolved_records("RECONCILED", "NOT_APPLIED")
    records[3]["business_operation_key"] = "refund:another-operation"
    with pytest.raises(ORACLE.OracleMismatch, match="another business operation"):
        ORACLE.reconcile_execution(*records)


def test_unknown_cannot_be_reconciled_by_asserting_final_without_resolved_execution():
    with pytest.raises(ORACLE.OracleMismatch, match="Unresolved execution"):
        ORACLE.reconcile_execution(*resolved_records("UNKNOWN", "UNRESOLVED"))


def duplicate_observation():
    return {"business_operation_key": KEY_VECTOR, "before": 0, "after": 1,
            "presented_permit_ids": ["permit-1", "permit-2"],
            "independent_recipient_source": "https://recipient.example.invalid/readback/op-1"}


def test_two_permits_require_one_recipient_effect_independent_of_catalog_expectation():
    observation = duplicate_observation()
    intent = resolved_records()[0]
    ORACLE.check_single_operation_duplicate_observation(intent, observation)
    # This must fail even though the old catalog schema accepts expected=2 for A19.
    observation["after"] = 2
    with pytest.raises(ORACLE.OracleMismatch, match="exactly one business effect"):
        ORACLE.check_single_operation_duplicate_observation(intent, observation)


@pytest.mark.parametrize("field,value", [
    ("before", True), ("after", 0), ("after", -1),
    ("presented_permit_ids", ["permit-1", "permit-1"]),
    ("presented_permit_ids", ["permit-1"]),
    ("independent_recipient_source", "  "), ("independent_recipient_source", True),
    ("business_operation_key", "refund:another-operation"),
])
def test_invalid_duplicate_operation_observations_are_rejected(field, value):
    observation = duplicate_observation()
    observation[field] = value
    with pytest.raises(ORACLE.OracleMismatch):
        ORACLE.check_single_operation_duplicate_observation(resolved_records()[0], observation)
