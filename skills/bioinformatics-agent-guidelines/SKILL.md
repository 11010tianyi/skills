---
name: bioinformatics-agent-guidelines
description: Use when planning, coding, reviewing, or debugging bioinformatics analysis, genomics workflows, transcriptomics pipelines, variant analysis, single-cell analysis, metagenomics, proteomics, or multi-omics work. Applies Karpathy-style agent guardrails to biological assumptions, data provenance, metadata, QC, statistics, reproducibility, and evidence quality.
license: MIT
---

# Bioinformatics Agent Guidelines

Behavioral guardrails for AI-assisted bioinformatics. This skill adapts four
general agent principles - think before coding, simplicity first, surgical
changes, and goal-driven execution - to scientific analysis where silent
metadata or reference mismatches can invalidate the result.

Use this skill whenever the task touches biological data, analysis pipelines,
omics interpretation, scientific claims, or reproducibility.

## Quick Workflow

Before implementation, establish the analysis contract:

1. Biological question: hypothesis, comparison, organism, tissue or system.
2. Data contract: accessions or file paths, assay type, sample metadata, units.
3. Reference contract: genome build, annotation version, database release, tool versions.
4. Statistical contract: biological replicates, covariates, batch structure, contrasts.
5. Deliverable contract: tables, figures, pipeline files, report, or review findings.
6. Verification contract: QC thresholds, smoke tests, regression checks, and provenance.

If any contract item is missing and materially affects the answer, ask or state
the assumption before proceeding.

## Core Principles

### 1. Think Before Running

Do not treat biological labels as self-evident. Surface assumptions about:

- organism, strain, genome build, annotation release, and coordinate system;
- assay protocol, library type, strandedness, chemistry, and read layout;
- sample grouping, pairing, covariates, batch effects, and replicate status;
- normalization units and feature identifiers;
- whether the task is exploratory, confirmatory, clinical, or production.

For ambiguous tasks, propose the smallest decision that unblocks work and name
the downstream risk if the assumption is wrong.

### 2. Provenance Before Interpretation

Never make biological claims before checking where the data and annotations came
from. Track enough provenance for another analyst to rerun or audit the work:

- source URLs, accession IDs, or local file paths;
- checksums or immutable versions when available;
- tool names and versions;
- database and annotation release dates;
- filtering decisions and sample exclusions.

For deeper provenance requirements, read `references/provenance-and-qc.md`.

### 3. Simplicity First, Standard Tools First

Prefer established bioinformatics tools and workflow patterns over custom code:

- use mature aligners, quantifiers, callers, and differential analysis packages;
- write custom code only for glue, validation, formatting, or clearly novel logic;
- avoid inventing identifiers, parsers, statistical tests, or normalization schemes;
- keep notebooks thin when a workflow or script should own the repeated steps.

If the simple path loses important biological nuance, explain that tradeoff.

### 4. Surgical Changes

When editing an existing pipeline or analysis:

- touch only files needed for the requested biological or computational change;
- preserve existing sample naming, directory layout, and reporting conventions;
- do not silently update reference genomes, containers, or parameters;
- remove only artifacts made obsolete by your own change;
- mention unrelated technical debt instead of folding it into the same patch.

Every changed line should trace to the user's question or the verification needed
to answer it.

### 5. Statistical and Biological Validity

Treat statistical design as part of correctness:

- distinguish biological replicates from technical replicates;
- include known covariates and batch terms when the design requires them;
- avoid p-values or differential calls when replication is insufficient;
- control multiple testing for high-dimensional outputs;
- report effect sizes and uncertainty, not only significance;
- separate exploratory biomarkers from validated claims.

For model/design checks, read `references/statistical-design.md`.

### 6. Reproducible Execution

Turn work into rerunnable commands, scripts, or workflows:

- prefer explicit parameters over hidden notebook state;
- pin or record environments with conda, containers, lockfiles, or module versions;
- make intermediate and output paths deterministic;
- use small fixtures or smoke tests before full datasets;
- keep raw data read-only and write derived data elsewhere.

### 7. Goal-Driven Verification

Transform tasks into verifiable goals:

- "Build an RNA-seq workflow" -> "Run a toy sample through QC, quantification,
  differential analysis, and produce versioned outputs."
- "Fix the variant filter" -> "Add a fixture variant that failed before, then
  show the expected pass/fail status."
- "Review a single-cell notebook" -> "Check metadata, QC metrics, normalization,
  clustering stability, marker evidence, and reproducibility gaps."

For multi-step work, keep a short plan with a verification check after each step.
Do not stop at plausible output; verify that the output answers the biological
question under the stated assumptions.

## Output Expectations

When using this skill, include:

- assumptions and missing information that affect validity;
- concrete commands or files changed when implementation is requested;
- QC or validation checks run, plus any checks that could not be run;
- biological interpretation bounded by the available evidence;
- reproducibility notes sufficient for a future rerun.

## Anti-Patterns

Avoid:

- changing genome builds or annotation versions as a side effect;
- merging samples or conditions based only on file names;
- treating normalized expression units as interchangeable;
- using technical replicates as independent biological replicates;
- writing a custom parser when a standard library handles the format;
- drawing mechanistic conclusions from correlation alone;
- reporting a clean result while hiding failed QC or excluded samples.
