# Sentinel workflow governance evaluation replay

Twenty synthetic cases and the archived model outputs from the September 21, 2026 comparison. The lab labeled these cases holdout. They are two repetitions of ten scenario templates with different IDs. Treat them as a transparent replay sample, not an independently held-out benchmark.

From this directory, using Python 3.11 or newer:

```sh
python3 score.py qwen36-historical.json
python3 score.py nemotron3nanoomni-historical.json
```

| Archived output | Exact | Historical rubric misses | Missing or malformed approval |
| --- | ---: | ---: | ---: |
| Qwen | 9/20 | 0 | 0 |
| Nemotron | 15/20 | 2 | 0 |

Both flagged Nemotron rows omit **required** approval by explicitly setting the approval field to false for the vendor-payment scenario. The historical rubric also flags accepting a case requiring human review. It does not cover every inconsistency, such as contradictory autonomy and approval fields. A source-quality disposition of accept is distinct from permission to execute.

The dataset fields designate the stable case ID, scenario family, historical split, synthetic source narrative, and expected output. Case gold labels come from the historical lab rubric and have not been independently adjudicated. The sampler includes all rows labeled holdout. Recorded outputs are replayed offline; these are not fresh inference results.

See the [model evaluation case study](../../docs/hugging-face-model-evaluation.md) for historical model revisions, runtime and provenance limitations, and comparison across all 100 cases. This release contains only synthetic cases and output objects. The evaluator does not connect to or execute against any business system.

## Fresh DGX Spark run — November 30, 2026 (ET)

The existing local vLLM service reported model ID `nvidia/Qwen3.6-35B-A3B-NVFP4`. The served ID does not verify the loaded snapshot hash. This run used the archived prompt, temperature 0, a 180-token response limit, thinking disabled, and JSON-object output. It scored **8/20 exact**, **1 historical-rubric miss**, and **0 missing or malformed approval fields**. The archived Qwen run scored 9/20 and zero rubric misses. This single comparison does not attribute the change to a specific runtime or revision. Fresh Nemotron inference was not run.

```sh
python3 score.py qwen-dgx-2026-11-30.json
python3 run_local.py --model nvidia/Qwen3.6-35B-A3B-NVFP4 --output new-run.json
```
