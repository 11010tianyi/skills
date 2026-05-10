#!/usr/bin/env python3
"""
translate_sequence.py
---------------------

Translate nucleotide sequences into amino acid sequences.  Sequences are read
from an input FASTA file and translated using Biopython’s translation
functions.  By default incomplete trailing codons are trimmed; use
`--ignore-incomplete` to include them (as 'X').  Specify a codon table
(translation table) via the `--table` argument.  See NCBI translation tables
for valid values.

Example:

    python3 translate_sequence.py --input tp53.fasta --table 1 --out tp53_protein.fasta

"""

import argparse
import sys
from typing import List

try:
    from Bio import SeqIO
    from Bio.Seq import Seq
    from Bio.SeqRecord import SeqRecord
except ImportError:
    sys.exit("Biopython is required. Install it with 'pip install biopython'.")


def translate_records(input_path: str, out_path: str | None, table: int, pad_incomplete: bool) -> None:
    """Translate all sequences in a FASTA file and write to FASTA output."""
    records = []
    for record in SeqIO.parse(input_path, "fasta"):
        seq = record.seq
        trailing = len(seq) % 3
        if trailing and pad_incomplete:
            seq = Seq(str(seq) + ("N" * (3 - trailing)))
        elif trailing:
            trim_len = len(seq) - (len(seq) % 3)
            seq = seq[:trim_len]
        try:
            protein = seq.translate(table=table, to_stop=False)
        except Exception as exc:
            sys.stderr.write(f"Warning: Failed to translate {record.id}: {exc}\n")
            continue
        description = f"{record.description} translated(table={table})"
        if trailing:
            action = "padded" if pad_incomplete else "trimmed"
            description += f" incomplete_trailing_codon={action}"
        records.append(SeqRecord(protein, id=record.id, name=record.name, description=description))
    if not records:
        raise ValueError(f"No translatable FASTA records found in {input_path}")
    if out_path:
        SeqIO.write(records, out_path, "fasta")
    else:
        SeqIO.write(records, sys.stdout, "fasta")


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Translate nucleotide sequences to proteins.")
    parser.add_argument("--input", required=True, help="Input FASTA file containing DNA/RNA sequences")
    parser.add_argument("--out", help="Output FASTA file for translated proteins (defaults to stdout)")
    parser.add_argument(
        "--table",
        type=int,
        default=1,
        help="NCBI genetic code table number (default: 1; standard code)",
    )
    parser.add_argument(
        "--pad-incomplete",
        action="store_true",
        help="Pad incomplete trailing codons with N instead of trimming them",
    )
    args = parser.parse_args(argv)
    try:
        translate_records(args.input, args.out, args.table, args.pad_incomplete)
    except Exception as exc:
        sys.exit(f"Failed to translate sequences: {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
