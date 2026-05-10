---
name: bioinformatics-dev-assistant
description: "Use when a user needs lightweight, scriptable bioinformatics development help: fetching NCBI nucleotide or protein sequences, computing FASTA GC content, translating coding sequences, pairwise sequence alignment, converting FASTA/FASTQ/GenBank/CSV/TSV files, or summarizing gene expression matrices. Prefer this for quick one-off analyses, small validation tasks, and reusable pipeline building blocks; use larger workflow tools for production-scale analyses."
license: MIT
---

# Bioinformatics Dev Assistant

Use this skill for small, deterministic bioinformatics utilities that are useful
inside development, QC, examples, tests, and one-off analyses. It is not a full
analysis pipeline; for production genomics or regulated work, treat the scripts
as helpers and keep provenance, references, and validation explicit.

## Quick Decision

- Fetch NCBI nucleotide/protein records: `scripts/fetch_sequence.py`
- Compute per-record GC content from FASTA: `scripts/compute_gc_content.py`
- Translate nucleotide FASTA to protein FASTA: `scripts/translate_sequence.py`
- Align exactly two FASTA records: `scripts/align_sequences.py`
- Convert sequence/table formats: `scripts/convert_format.py`
- Summarize expression matrices and sample correlations: `scripts/expression_stats.py`

For argument details and examples, read `references/REFERENCE.md`.

## Operating Rules

1. Inspect inputs first: file format, sequence type, sample layout, and expected output.
2. Install dependencies only when needed: `python3 -m pip install -r scripts/requirements.txt`.
3. Prefer writing outputs to explicit files so downstream steps are reproducible.
4. For network calls, require a real NCBI email via `--email` or `NCBI_EMAIL`.
5. For biological interpretation, report tool limits and avoid overclaiming.
6. Keep raw inputs unchanged; write derived files to a separate path.

## Common Commands

Run commands from this skill directory or use absolute paths.

```bash
python3 scripts/compute_gc_content.py --input input.fasta --out gc.tsv
python3 scripts/translate_sequence.py --input cds.fasta --out protein.fasta
python3 scripts/align_sequences.py --input pair.fasta --local --max-alignments 3
python3 scripts/convert_format.py --input reads.fastq --informat fastq --outformat fasta --out reads.fasta
python3 scripts/expression_stats.py --input expression.tsv --correlations --out expression_stats.tsv
python3 scripts/fetch_sequence.py --accessions NM_000546 --db nucleotide --out tp53.fasta --email user@example.com
```

## Output Expectations

When using a script, state:

- command run;
- input and output files;
- dependency or network requirements;
- any assumptions about sequence type, format, or expression matrix layout;
- quick sanity checks run on the output.

If a request needs a full workflow, batch processing at scale, variant calling,
read alignment, differential expression, or clinical interpretation, use this
skill only for small supporting steps and say what larger tool or workflow is
needed.
