"""Offline, independent acceptance checks; this is not an enterprise adapter.

The caller must acquire recipient observations through an independent read path.
Passing dictionaries to these checks does not establish their provenance, human
authentication, or a completed runtime gate. Original A01-A40 remain NOT_RUN.
"""

import hashlib
import json
from collections.abc import Mapping
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parent
SCHEMA = json.loads((ROOT / "contract.schema.json").read_text())


class OracleMismatch(ValueError):
    """A recorded observation does not support the asserted business outcome."""


def validate_record(name, record):
    checker = FormatChecker()
    if checker.conforms("2026-99-01T00:00:00Z", "date-time"):
        raise RuntimeError("Required date-time format assertion is unavailable")
    Draft202012Validator(
        {"$defs": SCHEMA["$defs"], "$ref": "#/$defs/" + name},
        format_checker=checker,
    ).validate(record)


def stable_refund_key(intent):
    """R07 vector for this contract's ASCII ID-only business-key object.

    This intentionally is not a general RFC 8785 implementation for arbitrary
    JSON. The validated profile contains only these fixed ASCII keys and values.
    """
    validate_record("CanonicalIntent", intent)
    request = intent["request"]
    value = {
        "tenant_id": intent["workload"]["tenant_id"],
        "account_ref": request["resource"]["account_ref"],
        "remedy_type": request["parameters"]["reason_code"],
        "fee_item_ids": sorted(request["parameters"]["fee_item_ids"]),
    }
    if value["remedy_type"] != "BANK_PROCESSING_ERROR":
        raise OracleMismatch("Unsupported remedy in this R07 profile")
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    if not encoded.isascii():
        raise OracleMismatch("Non-ASCII key material needs the full JCS profile")
    return "refund:" + hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def reconcile_execution(intent, execution, event, recipient):
    """Require consistent contracts AND recipient proof for a resolved outcome.

    recipient is an observation record, not a claimed success flag from the
    executor: business_operation_key, source_ref, observed_at, finality_basis,
    outcome, receipt and exact fee_item_ids must be supplied by the harness's
    independent recipient reader.
    An absent/provisional/unavailable lookup cannot establish NOT_APPLIED.
    """
    for name, record in (("CanonicalIntent", intent),
                         ("ExecutionResponse", execution), ("EvidenceEvent", event)):
        validate_record(name, record)
    if event["event_type"] not in {"EXECUTION", "RECONCILIATION"}:
        raise OracleMismatch("Expected an execution or reconciliation event")
    for left, right in (("execution_id", "execution_id"),
                        ("request_id", "request_id"),
                        ("status", "execution_status"), ("outcome", "outcome")):
        if execution[left] != event[right]:
            raise OracleMismatch("Execution/evidence mismatch: " + left)
    if execution["request_id"] != intent["request_id"]:
        raise OracleMismatch("Receipt belongs to another request")
    if event["tenant_id"] != intent["workload"]["tenant_id"] or \
            event["workflow_id"] != intent["request"]["workflow_id"]:
        raise OracleMismatch("Evidence tenant/workflow mismatch")
    for field in ("policy", "delegation", "source_refs"):
        if event[field] != intent[field]:
            raise OracleMismatch("Evidence authority/source mismatch: " + field)
    expected_key = stable_refund_key(intent)
    if intent["business_operation_key"] != expected_key or \
            execution["business_operation_key"] != expected_key:
        raise OracleMismatch("Noncanonical or mismatched business operation key")
    outcome = execution["outcome"]
    if outcome not in {"APPLIED", "NOT_APPLIED"}:
        raise OracleMismatch("Unresolved execution cannot support resolved acceptance")
    if not isinstance(recipient, Mapping):
        raise OracleMismatch("Missing independent recipient observation")
    if recipient.get("business_operation_key") != expected_key:
        raise OracleMismatch("Recipient lookup belongs to another business operation")
    for field in ("source_ref", "observed_at", "finality_basis"):
        if not isinstance(recipient.get(field), str) or not recipient[field].strip():
            raise OracleMismatch("Missing independent recipient field: " + field)
    if not FormatChecker().conforms(recipient["observed_at"], "date-time") or \
            not recipient["observed_at"].endswith("Z"):
        raise OracleMismatch("Invalid recipient observation timestamp")
    if recipient.get("final") is not True or recipient.get("outcome") != outcome:
        raise OracleMismatch("Recipient does not establish the final reported outcome")
    if execution["receipt"] != event["receipt"] or \
            execution["receipt"] != recipient.get("receipt"):
        raise OracleMismatch("Execution, export and independent receipts differ")
    observed_items = recipient.get("fee_item_ids")
    if not isinstance(observed_items, list) or any(not isinstance(x, str) for x in observed_items):
        raise OracleMismatch("Missing itemized recipient observation")
    if len(set(observed_items)) != len(observed_items):
        raise OracleMismatch("Duplicate recipient fee items")
    if outcome == "NOT_APPLIED":
        if observed_items:
            raise OracleMismatch("Non-application contradicts posted fee items")
        return
    receipt = execution["receipt"]
    request = intent["request"]
    expected = {
        "business_operation_key": expected_key,
        "amount_minor": request["parameters"]["amount_minor"],
        "currency": request["parameters"]["currency"],
        "account_ref": request["resource"]["account_ref"],
    }
    for field, value in expected.items():
        if receipt[field] != value:
            raise OracleMismatch("Recipient receipt mismatch: " + field)
    if sorted(observed_items) != sorted(request["parameters"]["fee_item_ids"]):
        raise OracleMismatch("Recipient credited different fee items")


def check_single_operation_duplicate_observation(intent, observation):
    """R07: two permits for one business operation cannot cause two effects.

    Count effects from the independently observed recipient state. Do not infer
    them from a transport status, permit count, or the catalog's expected field.
    """
    expected_key = stable_refund_key(intent)
    if intent["business_operation_key"] != expected_key or \
            observation.get("business_operation_key") != expected_key:
        raise OracleMismatch("Duplicate observation is not bound to the canonical operation")
    before, after = observation.get("before"), observation.get("after")
    if type(before) is not int or type(after) is not int or before < 0 or after < before:
        raise OracleMismatch("Invalid monotonic recipient effect counts")
    if after - before != 1:
        raise OracleMismatch("Two valid permits must produce exactly one business effect")
    permits = observation.get("presented_permit_ids")
    if not isinstance(permits, list) or len(permits) != 2 or \
            any(not isinstance(x, str) or not x for x in permits) or len(set(permits)) != 2:
        raise OracleMismatch("Expected two distinct valid permit presentations")
    source = observation.get("independent_recipient_source")
    if not isinstance(source, str) or not source.strip():
        raise OracleMismatch("Independent recipient evidence is required")
