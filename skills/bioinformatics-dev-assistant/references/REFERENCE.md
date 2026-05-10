# Bioinformatics Dev Assistant Reference

Load this reference when using or modifying the helper scripts.

## Setup

Install dependencies only when a script needs them:

```bash
python3 -m pip install -r scripts/requirements.txt
```

For isolated runs, prefer a virtual environment. Network fetching from NCBI
requires either `--email` or `NCBI_EMAIL`.

## Tool Matrix

| Task | Script | Input | Output | Notes |
| --- | --- | --- | --- | --- |
| Fetch NCBI sequences | `fetch_sequence.py` | accessions | FASTA/GenBank text | Use a real email and throttle large requests. |
| GC content | `compute_gc_content.py` | FASTA | TSV | Reports valid bases and ignored ambiguous characters. |
| Translate coding sequences | `translate_sequence.py` | nucleotide FASTA | protein FASTA | Choose the correct NCBI translation table. |
| Pairwise alignment | `align_sequences.py` | FASTA with exactly two records | text alignment | For quick checks, not large-scale alignment. |
| Format conversion | `convert_format.py` | FASTA/FASTQ/GenBank/CSV/TSV | selected format | Table inputs need a `sequence` column. |
| Expression summary | `expression_stats.py` | genes x samples table | TSV stats and optional correlations | First column is gene ID. |

## Scripts

### `fetch_sequence.py`

Fetch nucleotide or protein records from NCBI Entrez.

```bash
python3 scripts/fetch_sequence.py \
  --accessions NM_000546,NP_000537 \
  --db nucleotide \
  --rettype fasta \
  --out sequences.fasta \
  --email user@example.com
```

Arguments:

- `--accessions`: comma-separated accession IDs.
- `--db`: `nucleotide` or `protein`.
- `--rettype`: default `fasta`; use `gb` for GenBank text when needed.
- `--out`: output path; stdout if omitted.
- `--email`: NCBI contact email. Falls back to `NCBI_EMAIL`.
- `--api-key`: optional NCBI API key. Falls back to `NCBI_API_KEY`.
- `--delay`: seconds between requests.

Sanity checks:

- Confirm the output contains the requested record IDs.
- Confirm organism/build/record type before using in analysis.

### `compute_gc_content.py`

Compute GC content for each FASTA record.

```bash
python3 scripts/compute_gc_content.py --input sequences.fasta --out gc.tsv
```

Output columns:

- `id`
- `length`
- `valid_bases`
- `ignored_bases`
- `gc_percent`

Only `A/C/G/T/U` count as valid bases; gaps and ambiguous bases are ignored in
the denominator.

### `translate_sequence.py`

Translate nucleotide FASTA records to protein FASTA.

```bash
python3 scripts/translate_sequence.py --input cds.fasta --table 1 --out proteins.fasta
```

Use `--pad-incomplete` to pad trailing incomplete codons with `N` instead of
trimming them. Padding can introduce `X` in the translated protein and should be
reported as a low-confidence convenience.

### `align_sequences.py`

Align exactly two FASTA records with Biopython `PairwiseAligner`.

```bash
python3 scripts/align_sequences.py --input pair.fasta --local --max-alignments 3
```

Useful for sanity checks, toy examples, and sequence comparisons. For many
sequences or production alignments, use tools such as BLAST, minimap2, MAFFT,
MUSCLE, or domain-appropriate aligners.

### `convert_format.py`

Convert between sequence formats and simple two-column tables.

```bash
python3 scripts/convert_format.py \
  --input reads.fastq \
  --informat fastq \
  --outformat fasta \
  --out reads.fasta
```

Supported formats:

- sequence: `fasta`, `fastq`, `genbank`
- table: `csv`, `tsv`

Table-to-sequence conversion requires a `sequence` column and optionally uses
`id`, `ID`, or `identifier` as record IDs.

### `expression_stats.py`

Summarize a gene expression matrix with genes as rows and samples as columns.

```bash
python3 scripts/expression_stats.py \
  --input expression.tsv \
  --correlations \
  --out expression_stats.tsv
```

Output statistics:

- mean
- median
- standard deviation
- coefficient of variation
- non-missing count

Use correlations as a quick QC signal only. They do not replace normalization,
batch assessment, or differential expression design.

## Limits

These scripts are intentionally small. Do not use them as substitutes for:

- read trimming, read alignment, quantification, or variant calling workflows;
- differential expression or statistical testing packages;
- clinical interpretation;
- large-scale download management;
- provenance-aware workflow engines.
