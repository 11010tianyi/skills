# Statistical Design Checklist

Load this reference when the task involves differential analysis, association
testing, biomarker claims, enrichment analysis, classification, or causal language.

## Design Questions

Clarify:

- What is the experimental unit?
- Which replicates are biological and which are technical?
- What are the primary and secondary contrasts?
- Which covariates are known before seeing the outcome?
- Is there pairing, repeated measures, family structure, donor structure, or batch?
- Is the analysis exploratory or confirmatory?

## Guardrails

- Do not treat technical replicates as independent biological replicates.
- Do not run differential analysis with no real replication unless it is explicitly
  framed as exploratory and limitations are stated.
- Use design formulas that match the sample structure.
- Control false discovery rate or family-wise error when testing many features.
- Prefer effect size plus uncertainty over significance-only reporting.
- Keep train/test boundaries clean; do not leak feature selection across splits.
- For enrichment, define the background gene universe from detectable/tested genes.

## Evidence Language

Use bounded language:

- "associated with" for observational associations;
- "differentially abundant/expressed under this design" for tested contrasts;
- "candidate marker" for exploratory markers;
- "supports" or "is consistent with" when mechanism is not directly tested.

Avoid causal or clinical-actionable phrasing unless the study design and evidence
actually support it.
