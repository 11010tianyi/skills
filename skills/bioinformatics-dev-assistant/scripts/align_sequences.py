#!/usr/bin/env python3
"""
align_sequences.py
------------------

Perform pairwise alignment between two sequences using Biopython's
PairwiseAligner. Sequences must be supplied in a FASTA file containing exactly
two records. By default a global alignment is performed with match score 1,
mismatch 0, open gap penalty -0.5 and extend gap penalty -0.1.  Use the
`--local` flag to perform a local alignment instead.  The script prints
alignment(s) with scores to standard output or writes to a specified file.

Example:

    python3 align_sequences.py --input two_genes.fasta --local --out alignment.txt

"""

import argparse
from itertools import islice
import sys
from typing import List

try:
    from Bio import SeqIO
    from Bio.Align import PairwiseAligner
except ImportError:
    sys.exit("Biopython is required. Install it with 'pip install biopython'.")


def read_two_sequences(path: str) -> tuple[str, str, str, str]:
    """Read two sequences from a FASTA file.  Returns (id1, seq1, id2, seq2)."""
    records = list(SeqIO.parse(path, "fasta"))
    if len(records) != 2:
        raise ValueError(f"Expected exactly two sequences, found {len(records)} in {path}")
    return records[0].id, str(records[0].seq), records[1].id, str(records[1].seq)


def perform_alignment(seq1: str, seq2: str, local: bool):
    """Perform pairwise alignment and return the list of alignments."""
    aligner = PairwiseAligner()
    aligner.mode = "local" if local else "global"
    aligner.match_score = 1
    aligner.mismatch_score = 0
    aligner.open_gap_score = -0.5
    aligner.extend_gap_score = -0.1
    return aligner.align(seq1, seq2)


def format_alignment(align) -> str:
    """Format an alignment object into a human‑readable string."""
    return f"Score: {align.score}\n{align}"


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pairwise sequence alignment")
    parser.add_argument("--input", required=True, help="FASTA file containing exactly two sequences to align")
    parser.add_argument("--out", help="Output file (defaults to stdout)")
    parser.add_argument("--local", action="store_true", help="Use local (Smith–Waterman) alignment instead of global")
    parser.add_argument("--max-alignments", type=int, default=5, help="Maximum number of alignments to print")
    args = parser.parse_args(argv)
    try:
        id1, seq1, id2, seq2 = read_two_sequences(args.input)
    except Exception as exc:
        sys.exit(f"Error reading input file: {exc}")
    alignments = perform_alignment(seq1, seq2, args.local)
    total = len(alignments)
    out_lines = []
    for i, align in enumerate(islice(alignments, args.max_alignments), start=1):
        out_lines.append(f"Alignment {i} of {total} between {id1} and {id2}:")
        out_lines.append(format_alignment(align))
        out_lines.append("")
    text = "\n".join(out_lines)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as out_handle:
            out_handle.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
