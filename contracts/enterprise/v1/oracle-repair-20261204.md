# Offline contract and oracle repair — December 4, 2026

## Disposition

This is a bounded correction to the proposed Phase 1 contract package. It does
not implement an enterprise integration or approve the full acceptance oracle.
All forty A01–A40 runtime cases remain **NOT_RUN**, and runtime execution remains
**NOT_IMPLEMENTED**. The original acceptance catalog, baseline, and catalog schema
are preserved byte for byte from commit
`037c4e85862b8d7a35a27ffea3a15b935e4061ed`.

## Corrections and offline checks

| Defect or gap | Correction | Limit of the evidence |
| --- | --- | --- |
| EvidenceEvent accepted UNKNOWN with an APPLIED receipt although ExecutionResponse rejected it. | Apply the same R09 state/outcome/receipt rules to evidence exports, including unresolved, failed, pending and reconciled states. An absent execution status cannot carry an outcome or receipt. | This validates message shapes and state labels, not actual bank state or state-transition history. |
| Action-request HTTP response schemas allowed a disposition inconsistent with the response code. | Bind 201 to ALLOW, 202 to REQUIRE_APPROVAL or FALLBACK, and 403 to DENY or an error envelope. | No HTTP endpoint is implemented or exercised by these checks. |
| Schema-valid receipt fields could contradict the operation or intended effect. | `reconcile_execution` validates each contract, then compares request/execution identifiers, tenant/workflow, policy/delegation/source revisions, canonical business key, exact receipt, amount, currency, account and fee items against an independently supplied recipient observation. The recipient lookup must name the exact operation key, including for non-application. Final non-application also needs an explicit finality basis, a null receipt and no posted fee items. | The caller must acquire the recipient observation independently. Passing a dictionary does not prove its provenance, authenticate the recipient, verify signatures, or establish finality. |
| The catalog schema allowed an A19 expected new-effect count of two. | A separate offline duplicate-operation check binds the recipient observation to the canonical intent's operation key and requires two distinct permit presentations and exactly one independently observed new business effect, regardless of the catalog's expected field. | The original catalog schema remains permissive and the original case is not executed. This count check does not prove permit validity, race ordering, per-item uniqueness, or durable recovery. |

`stable_refund_key` implements the fixed ASCII identifier profile in R07. Its
fixed test vector is:

```json
{"account_ref":"acct-token-804","fee_item_ids":["fee-91","fee-92"],"remedy_type":"BANK_PROCESSING_ERROR","tenant_id":"cedar-bank"}
```

Expected key:
`refund:c450b2c8e9d9366ae1d2eeb8ccf9941734c6f171097b6876a707bf34903bbff0`.
This function is **not a general RFC 8785 canonicalizer** or an implementation of
the full canonical-intent digest. It validates the contract's ASCII-only key
material and sorts its unique fee-item IDs before hashing.

## Verification

Install the repository's development dependencies in an isolated environment,
then run:

```bash
python -m pytest -q tests/test_enterprise_contracts.py tests/test_enterprise_oracle_checks.py
python -m pytest -q
```

The new tests use synthetic inputs, normative state combinations, the fixed key
vector, mismatched receipt and authority records, incomplete recipient records,
and a two-effect negative case. They never call the existing Sentinel engine to
generate the expected result. The original fixtures are not edited to make tests
pass. A successful test run is an **offline contract-regression result**, not an
enterprise runtime acceptance result.

## Remaining release requirements

The acceptance oracle still needs a reviewed executable forty-case harness with
explicit actors, inputs, synchronization barriers, expected before/after state,
receipt provenance, and fault/recovery observations. Case-specific admission and
reconciliation errors identified in the independent review remain open, including
A17/A37 baseline-effect accounting, A24 failure timing, and A27/A28 prerequisites.
Overlapping fee-item sets, partial refunds, in-flight revocation and safe recovery
need independently accepted policy and runtime tests.

Real human identity, authenticated reviewer role and maker separation, real
enterprise adapters, independent bank readback, externally acknowledged evidence,
signed or externally anchored retention, and release-owner approval are still
separate evidence-dependent requirements. No deployed service, website, bank,
source Page, original acceptance status, or release gate is changed by this code.

## Preserved fixture hashes

| File | SHA-256 |
| --- | --- |
| `fixtures/acceptance-cases.json` | `6bbcfdf0353995b134aeccc427e1579ed07c3b1b60720e017d9a9d1113211138` |
| `fixtures/acceptance-baseline.json` | `9c7e1f83c73509cf38eefaaac2e848ff8115daa152c891d6dccc8cbde3bd82d9` |
| `fixtures/acceptance-catalog.schema.json` | `34c2c8b59d52f1db8532d01c24c142334be7361450ebdb69d780b554cfe4fa73` |
