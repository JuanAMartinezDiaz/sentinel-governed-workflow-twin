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
