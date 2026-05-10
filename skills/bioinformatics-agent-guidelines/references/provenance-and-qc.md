# Provenance and QC Checklist

Load this reference when the task involves new data, external datasets, pipeline
outputs, or biological interpretation.

## Provenance

Record:

- data source: accession, URL, local path, database, or collaborator handoff;
- immutable identifiers: checksums, commit SHA, DOI, SRA/GEO/ENA IDs, release tags;
- organism, genome build, annotation release, transcriptome release, and database date;
- tool names, versions, containers, conda envs, or module versions;
- commands, parameters, config files, and random seeds;
- sample exclusions and filtering thresholds.

## Minimum QC Questions

Ask:

- Do sample counts match the metadata table?
- Are group labels, replicate labels, and paired-sample IDs unambiguous?
- Are read layouts, strandedness, and chemistry compatible with the tools used?
- Are reference files consistent with feature IDs and coordinates?
- Did any sample fail a predeclared QC gate?
- Are batch effects visible or expected from collection and processing metadata?
- Are derived outputs traceable back to raw or primary inputs?

## Common Omics-Specific Checks

RNA-seq:

- per-sample read quality, adapter content, mapping or pseudoalignment rate;
- library strandedness and feature assignment rate;
- gene count distributions and outlier samples;
- PCA or MDS colored by condition, batch, and known covariates.

Single-cell:

- cell count, UMI count, detected genes, mitochondrial/ribosomal fraction;
- doublet handling, ambient RNA handling, and batch integration assumptions;
- marker support for annotations and cluster stability checks.

Variant analysis:

- reference build and contig naming;
- coverage, call rate, quality depth, allele balance, strand bias;
- normalization, left alignment, and consistent representation before merging.

Metagenomics:

- host depletion assumptions, contamination controls, database release;
- taxonomic classifier version and confidence thresholds;
- compositionality-aware interpretation for abundance comparisons.

## Reporting

Report QC as a gate, not decoration. If a sample or analysis fails a gate, say
what was excluded, retained, or downgraded in confidence.
