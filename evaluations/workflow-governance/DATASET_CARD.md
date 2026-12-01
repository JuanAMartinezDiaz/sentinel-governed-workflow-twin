---
language:
- en
tags:
- synthetic
- ai-governance
- model-evaluation
size_categories:
- n<1K
configs:
- config_name: default
  data_files:
  - split: replay
    path: cases.json
---

# Sentinel Workflow Governance Replay

A public teaching and reproducibility sample of 20 synthetic workflow narratives from the Sentinel September 2026 lab comparison. Each row includes a stable case ID, scenario-family number, historical split label, source text, and four expected output fields: disposition, autonomy, human approval, and gap code.

The published replay split contains all historical holdout-labeled rows. There are ten distinct scenario templates, each repeated twice. Use the sample to audit scoring behavior and reproduce archived metrics. Do not use it to estimate model generalization, to make production authorization decisions, or as an independent held-out benchmark.

The examples contain fictional workflow descriptions. Gold labels follow the original lab rubric and lack independent adjudication. An accept disposition describes source quality and carries no execution authority.

[Scorer, original prompt, archived outputs and limitations](https://github.com/JuanAMartinezDiaz/sentinel-governed-workflow-twin/pull/11)
