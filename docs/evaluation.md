# Evaluation

The Resume Analyzer includes an offline evaluation suite that runs without OpenAI API access.

## Metrics

| Metric | Meaning |
| --- | --- |
| Skill detection rate | Whether expected resume skills are extracted. |
| Gap detection rate | Whether expected missing skills are detected as gaps. |
| Score threshold rate | Whether the match score is within the expected band for the case. |
| Suggestion coverage rate | Whether the analyzer produces suggestions and rewritten bullets. |
| Overall pass rate | Whether each case passes all checks. |
| Average latency | Local end-to-end analysis runtime. |

## Run

```bash
PYTHONPATH=src uv run resume-analyzer-evaluate
```

Reports:

- `reports/evaluation-report.md`
- `reports/evaluation-report.json`

## Why This Matters

Resume analysis can easily become vague if it only asks an LLM for advice. This benchmark proves that core product behavior is measurable: skill extraction, gap detection, score calibration, and improvement coverage.

## Future Improvements

- Add real anonymized resume/JD pairs.
- Add score calibration buckets for low, medium, and high fit.
- Add LLM-as-judge review for rewritten bullet quality.
- Add bias and fairness checks for sensitive attributes.
- Store reports as CI artifacts.
