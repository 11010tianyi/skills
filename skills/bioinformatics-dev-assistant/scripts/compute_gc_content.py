#!/usr/bin/env python3
"""
compute_gc_content.py
---------------------

Compute the GC content of sequences contained in a FASTA file. GC content is
calculated as the percentage of nucleotides that are either guanine (G) or
cytosine (C) in each sequence. The script reads one or more sequences from
the input FASTA and writes a tab-separated table.

Example:

    python3 compute_gc_content.py --input tp53.fasta --out gc.tsv

If no output file is provided, results are printed to standard output.
"""

import argparse
import sys
from typing import List, TextIO

try:
    from Bio import SeqIO
except ImportError:
    sys.exit("Biopython is required. Install it with 'pip install biopython'.")


VALID_BASES = set("ACGTU")


def gc_metrics(seq: str) -> tuple[int, int, int, float]:
    """Return length, valid bases, ignored bases, and GC percentage."""
    seq_upper = seq.upper()
    length = len(seq_upper)
    valid = [base for base in seq_upper if base in VALID_BASES]
    valid_count = len(valid)
    ignored = length - valid_count
    if valid_count == 0:
        return length, valid_count, ignored, 0.0
    gc_count = sum(1 for base in valid if base in {"G", "C"})
    return length, valid_count, ignored, 100.0 * gc_count / valid_count


def gc_percent(seq: str) -> float:
    """Calculate GC percentage for a DNA/RNA sequence."""
    return gc_metrics(seq)[3]


def compute_gc(input_path: str, out_handle: TextIO, header: bool = True) -> None:
    """Parse a FASTA and write GC contents to the provided handle."""
    if header:
        out_handle.write("id\tlength\tvalid_bases\tignored_bases\tgc_percent\n")
    count = 0
    for record in SeqIO.parse(input_path, "fasta"):
        count += 1
        length, valid_count, ignored, gc = gc_metrics(str(record.seq))
        out_handle.write(f"{record.id}\t{length}\t{valid_count}\t{ignored}\t{gc:.2f}\n")
    if count == 0:
        raise ValueError(f"No FASTA records found in {input_path}")


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compute GC content from FASTA sequences.")
    parser.add_argument("--input", required=True, help="Input FASTA file")
    parser.add_argument("--out", help="Output TSV file (defaults to stdout)")
    parser.add_argument("--no-header", action="store_true", help="Do not write a TSV header")
    args = parser.parse_args(argv)
    try:
        if args.out:
            with open(args.out, "w", encoding="utf-8") as out_handle:
                compute_gc(args.input, out_handle, header=not args.no_header)
        else:
            compute_gc(args.input, sys.stdout, header=not args.no_header)
    except Exception as exc:
        sys.exit(f"Failed to compute GC content: {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
