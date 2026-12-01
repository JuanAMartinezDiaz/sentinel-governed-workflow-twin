# Sentinel Governed Workflow Twin

**A public reference implementation for governed agentic workflow execution.**

[![CI](https://github.com/JuanAMartinezDiaz/sentinel-governed-workflow-twin/actions/workflows/ci.yml/badge.svg)](https://github.com/JuanAMartinezDiaz/sentinel-governed-workflow-twin/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![Data](https://img.shields.io/badge/examples-synthetic-success)

## Case study and governance evidence

[Read the case study](docs/case-study.md) for my contribution, design decisions, and limitations. The [NIST AI RMF crosswalk](docs/framework-alignment.md) connects selected outcomes to controls, tests, and remaining gaps. [Dated verification](docs/verification-2026-11-09.md) identifies the reviewed revision and results.

[Read the Hugging Face model-evaluation case study](docs/hugging-face-model-evaluation.md) for a separate local comparison of Qwen and Nemotron candidates, the observed failure patterns, and the resulting development decision. The public reference does not integrate a language model.

[Replay the archived model comparison](evaluations/workflow-governance/README.md) using the published synthetic sample, per-case outputs, and Python scorer.

## 3-minute executive review

**[Open the live Sentinel governance demo](https://juanamartinezdiaz.github.io/sentinel-governed-workflow-twin/)**

![Decision X-Ray 2.0](docs/assets/decision-xray2-live.png)

A fast review path:

1. **See the workflow transformation** — [baseline vs. governed redesign](docs/workflow-before-after.md)
2. **Inspect the authorization boundary** — use the scenarios in the [live demo](https://juanamartinezdiaz.github.io/sentinel-governed-workflow-twin/)
3. **Inspect the decision evidence** — [sample evidence record](examples/evidence_record.example.json)
4. **Run the reference engine** — [three-minute demo instructions](RUN_DEMO.md)
5. **Inspect the tests** — [governance test suite](tests/)
6. **Inspect the security model** — [public threat model](docs/threat-model.md)

Sentinel Governed Workflow Twin demonstrates a specific proposition:

> **An AI system may be capable of taking an action without being authorized to take that action.**

This repository shows how an enterprise workflow can be represented as a digital twin, redesigned with agentic AI, and executed through explicit authority checks that produce structured evidence.

It is a **public-safe reference implementation**, not the proprietary Sentinel product codebase. All examples are synthetic.

## Current project status

Developed by **Juan A. Martinez Diaz, founder of Bounded Agentic Intelligence (BAI)**. This public reference is separate from the proprietary Sentinel product. The browser visualization illustrates control paths; the Python reference engine provides executable tests and evidence export. Synthetic benchmark figures are illustrative design inputs, not measured customer savings.

**[Project portfolio](https://github.com/JuanAMartinezDiaz/JuanAMartinezDiaz/blob/main/PROJECTS.md)** · **[Development and release gates](docs/release-readiness-framework.md)** · **[Open acceptance work](https://github.com/JuanAMartinezDiaz/sentinel-governed-workflow-twin/issues)**

## Why this exists

Many AI demonstrations stop at model capability: the model can classify, recommend, generate, plan, or call a tool.

Enterprise deployment requires additional questions:

- Is the agent registered?
- Is the action inside its delegated authority?
- Is the requested tool permitted?
- Does the action exceed the agent's risk ceiling?
- Is human approval required?
- Is confidence sufficient for the action class?
- What happens when a decision cannot proceed?
- Can a consequential tool be invoked without passing the governance boundary?
- Can the organization reconstruct what happened afterward?
- Did the redesigned workflow actually improve cycle time, cost, quality, or control effectiveness?

This reference implementation makes those questions executable.

## Architecture

```mermaid
flowchart LR
    W[Workflow Twin] --> P[Agent Proposal]
    P --> A[Authority Registry]
    A --> R[Decision Arbitration]
    R -->|Allow| G[Signed Execution Permit]
    R -->|Human Review| H[Approval Gate]
    H --> R
    R -->|Fallback / Deny| F[Bounded Safe Path]
    G --> X[Protected Executor]
    X --> E[Evidence Ledger]
    E --> M[Outcome Metrics]
    M --> W
```

The protected executor rejects direct execution unless the action carries a valid permit issued after arbitration.

## What is implemented

- **Workflow Twin** — machine-readable workflow steps, action classes, risk, proposed autonomy, and control points.
- **Authority Registry** — declared agent action classes, tools, and risk ceilings.
- **Deterministic Arbitration** — registered identity, delegated action, tool permission, risk ceiling, confidence, approval requirement, and bounded fallback.
- **Protected Execution Gateway** — HMAC-signed permits bind authorization to the exact proposed action.
- **Evidence Ledger** — structured decision trace including action fingerprint, disposition, checks, and permit status.
- **Outcome Metrics** — baseline-to-redesign comparison for cycle time, cost units, defects, human touches, and evidence completeness.
- **Synthetic 17-step financial-services workflow** — a reproducible enterprise-style example containing low-, moderate-, and high-risk steps.
- **Reference governance regression tests** — including direct-execution rejection and permit-tampering tests.
- **Continuous Integration** — GitHub Actions runs the test suite on every push and pull request.
- **Threat model** — documented misuse cases, trust boundaries, mitigations, and deliberate limitations.

## Quick start

### Safety monitoring during twin creation

The [safety-monitoring design tool](docs/safety-monitoring.md) generates a versioned
companion for each workflow step covering six monitoring goals. It binds the
design to the exact workflow content and reports unresolved owners, signals,
rules and acceptance requirements. A five-step synthetic dispute fixture is
included. This increment validates design documents; runtime monitors and
operational acceptance are not connected, and release remains blocked.

```bash
python -m scripts.safety_monitoring check \
  --workflow examples/synthetic_dispute_monitoring_workflow.json \
  --workflow-version synthetic-dispute-v1 \
  --specification examples/synthetic_dispute_monitoring_specification.json
```

Install the development dependencies below first. The included draft deliberately
returns exit code 2 because ownership and integration details remain unresolved.

### Run the existing reference demo

```bash
git clone https://github.com/JuanAMartinezDiaz/sentinel-governed-workflow-twin.git
cd sentinel-governed-workflow-twin

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -e ".[dev]"

pytest -q
python -m sentinel_ref.cli
```

## Synthetic demo API

The Decision X-Ray can call the same Python reference engine through two small HTTP routes:

- `GET /api/health` reports the service mode and available fixed scenarios.
- `POST /api/demo` accepts exactly `{"scenario":"..."}` and returns the real engine decision trace and request-scoped evidence events.

<!-- BEGIN SYNTHETIC SCENARIOS -->
The API supports **6 fixed synthetic scenarios**, all **6 available in Decision X-Ray**. No scenarios are API-only.

| API scenario | Visual selection | Decision | Simulated execution |
|---|---|---|---|
| `low-risk-read` | LOW RISK READ | `ALLOW` | `SUCCEEDED` |
| `high-risk-pending` | HIGH RISK / NO APPROVAL | `REQUIRE_APPROVAL` | `BLOCKED` |
| `high-risk-approved-demo` | HIGH RISK / SIMULATED APPROVAL | `ALLOW` | `SUCCEEDED` |
| `direct-executor-bypass` | BYPASS ATTEMPT | `BLOCKED` | `BLOCKED` |
| `low-confidence-draft` | LOW CONFIDENCE | `FALLBACK` | `BLOCKED` |
| `unapproved-tool` | UNAPPROVED TOOL | `DENY` | `BLOCKED` |
<!-- END SYNTHETIC SCENARIOS -->

To serve the existing visual demo and API together on Vercel, connect this repository with its root directory set to the repository root and Framework Preset set to **Other**. `vercel.json` explicitly disables single-app Python auto-detection, serves the `docs/` site and keeps the Python routes under `/api`. The public GitHub Pages demo remains useful as a visual reference but has no Python runtime, so its status indicator will explain when the engine API is unavailable. No API keys or secrets are required for these synthetic scenarios.

This is a demonstrator, not the production Sentinel backend: it has no user accounts, tenant isolation, customer-data ingestion, durable evidence storage, model integration, live business tools, or deployment-specific abuse controls. Do not send customer, account, or other confidential information to it.

The API rejects arbitrary workflow/customer payloads. Approval is simulated, and all operations use fixed synthetic values. Evidence is returned only in the response, not persisted across requests. Decisions, traces and execution outcomes are deterministic; evidence IDs and timestamps are request-specific. For the bypass scenario, the ledger records the governed approval-required request; the subsequent direct-call rejection is shown in the response trace.

These reference scenarios do **not** implement or satisfy [issue #5](https://github.com/JuanAMartinezDiaz/sentinel-governed-workflow-twin/issues/5), which specifies separate acceptance fixtures for proprietary workflow ingestion. No proprietary implementation or customer data is included here.

### Keeping the scenario contract in sync

`api/scenarios.py` is the authoritative catalog of fixed inputs and display metadata. After changing it or the engine, run `python -m scripts.sync_demo_scenarios` to regenerate the browser's illustrative traces, HTML choices, README table and demo instructions. Then run `python -m scripts.sync_demo_scenarios --check`, `python -m pytest -q`, and `node --test tests/test_demo_client.mjs` (Node 22+). Fixed expected outcomes in the regression suite remain independent of generated outputs.

When updating a PR with the synthetic API scenario summary, copy the exact output of `python -m scripts.sync_demo_scenarios --pr-summary` into its description. CI validates that marked block on PR updates and description edits. Current test totals belong in dated verification evidence, not static marketing badges.

## Repository map

```text
sentinel-governed-workflow-twin/
├── sentinel_ref/
│   ├── models.py
│   ├── authority.py
│   ├── arbitration.py
│   ├── gateway.py
│   ├── evidence.py
│   ├── metrics.py
│   └── cli.py
├── examples/
│   └── synthetic_bank_workflow.json
├── benchmarks/
│   ├── baseline.json
│   ├── governed_redesign.json
│   └── results.md
├── schemas/
│   ├── workflow.schema.json
│   └── evidence.schema.json
├── docs/
│   ├── ARCHITECTURE.md
│   ├── capability-vs-authority.md
│   ├── evidence-model.md
│   └── framework-alignment.md
├── RUN_DEMO.md
├── tests/
├── .github/workflows/ci.yml
└── SECURITY.md
```

## A concrete example

A synthetic workflow agent proposes a consequential state change.

1. The agent can generate the action.
2. The action is classified as **HIGH** risk.
3. The authority registry confirms the agent may propose that action.
4. The approved-tool registry confirms the tool is known.
5. The arbitration engine determines human approval is required.
6. No execution permit is issued until approval is present.
7. The protected executor rejects any direct call that lacks a valid permit.
8. The final decision and control trace are written to the evidence ledger.

The difference between **capability** and **authority** is therefore represented in code, not only policy language.

## Synthetic benchmark

The included benchmark is deliberately illustrative and does **not** represent a client or employer process.

| Metric | Baseline | Governed redesign |
|---|---:|---:|
| Cycle time | 960 min | 190 min |
| Cost units | 100 | 36 |
| Quality defects | 7.5% | 2.0% |
| Human touches | 17 | 6 |
| Decision-evidence completeness | 45% | 100% |

The important design requirement is not the particular numbers. It is that an AI workflow redesign should declare which outcomes it expects to improve and preserve evidence sufficient to test the claim.

## Framework alignment

The repository contains implementation-oriented alignment notes for:

- **NIST AI Risk Management Framework (AI RMF) 1.0** and the Generative AI Profile
- **MITRE ATLAS** adversarial threat knowledge base for AI systems
- **OWASP Top 10 for Agentic Applications 2026**

The alignment notes are not compliance claims. They show where Sentinel reference controls address related governance and security concerns.

## Security boundary

This repository demonstrates the **application-layer pattern** for non-bypassable authorization by requiring a signed execution permit.

A production-grade boundary should add stronger isolation appropriate to the deployment environment—for example separate-process policy enforcement, workload identity, operating-system sandboxing, least-privilege tool credentials, network policy, or equivalent controls. The public reference implementation intentionally does not expose private Sentinel enforcement code.

## Design principles

1. **Capability does not confer authority.**
2. **Every consequential action should have a declared decision path.**
3. **Authority should be narrower than capability.**
4. **Fallback behavior should be designed before failure occurs.**
5. **Human approval should be explicit and testable.**
6. **Governance decisions should emit evidence.**
7. **Workflow transformation should be measured against a baseline.**

## Author

**Juan A. Martinez Diaz, MBA**  
AI Governance • Agentic Systems • Workflow Intelligence • Operational Risk  
[juanmartinez.ai](https://www.juanmartinez.ai)

## License

MIT License. See [LICENSE](LICENSE).

## Review an execution evidence package

```bash
python -m sentinel_ref.cli --evidence-package /tmp/sentinel-evidence.json
```

The synthetic demo now preserves effective policy and delegated authority,
correlates each decision with observed execution, and exports an inspectable JSON
package. See [the evidence model](docs/evidence-model.md) for the control mapping
and the production limitations. An authorization record is distinct from proof
that a tool executed successfully.
