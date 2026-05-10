#!/usr/bin/env python3
"""
convert_format.py
-----------------

Convert between common bioinformatics file formats using Biopython’s SeqIO.
Supported input/output formats include fasta, fastq, genbank, tsv, csv and
tabular formats.  For sequence formats the script preserves record IDs and
descriptions.  When converting from sequence formats to table formats, each
sequence becomes a row with columns for the identifier and the sequence.

Example:

    python3 convert_format.py --input reads.fastq --informat fastq --outformat fasta --out reads.fasta

"""

import argparse
import contextlib
import sys
from typing import List

try:
    import csv
    from Bio import SeqIO
    from Bio.Seq import Seq
    from Bio.SeqRecord import SeqRecord
except ImportError:
    sys.exit("Biopython is required. Install it with 'pip install biopython'.")


TABLE_TYPES = {"csv", "tsv"}
SEQUENCE_TYPES = {"fasta", "fastq", "genbank"}


def output_handle(out_file: str | None):
    """Return a writable handle without closing stdout."""
    if out_file:
        return open(out_file, "w", newline="", encoding="utf-8")
    return contextlib.nullcontext(sys.stdout)


def seqio_convert(input_file: str, informat: str, outformat: str, out_file: str | None) -> None:
    """Convert sequence formats with SeqIO."""
    records = SeqIO.parse(input_file, informat)
    if outformat in {"csv", "tsv"}:
        delimiter = "," if outformat == "csv" else "\t"
        with output_handle(out_file) as fh:
            writer = csv.writer(fh, delimiter=delimiter)
            writer.writerow(["id", "sequence"])
            count = 0
            for rec in records:
                count += 1
                writer.writerow([rec.id, str(rec.seq)])
        sys.stderr.write(f"Converted {count} records from {informat} to {outformat}\n")
        return
    # Otherwise write using SeqIO
    if out_file:
        count = SeqIO.write(records, out_file, outformat)
    else:
        count = SeqIO.write(records, sys.stdout, outformat)
    sys.stderr.write(f"Converted {count} records from {informat} to {outformat}\n")


def table_to_fasta(input_file: str, informat: str, outformat: str, out_file: str | None) -> None:
    """Convert a table file (csv/tsv) into a sequence file."""
    delimiter = "," if informat == "csv" else "\t"
    records = []
    with open(input_file, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter=delimiter)
        if not reader.fieldnames:
            raise ValueError("Table is missing a header row")
        for row in reader:
            seq_str = row.get("sequence") or row.get("seq") or row.get("Sequence")
            if not seq_str:
                raise ValueError("Table must contain a 'sequence' column")
            rec_id = row.get("id") or row.get("ID") or row.get("identifier") or "unknown"
            record = SeqRecord(Seq(seq_str), id=str(rec_id), description="converted from table")
            records.append(record)
    if out_file:
        SeqIO.write(records, out_file, outformat)
    else:
        SeqIO.write(records, sys.stdout, outformat)


def table_to_table(input_file: str, informat: str, outformat: str, out_file: str | None) -> None:
    """Convert CSV to TSV or TSV to CSV while preserving columns."""
    in_delimiter = "," if informat == "csv" else "\t"
    out_delimiter = "," if outformat == "csv" else "\t"
    with open(input_file, newline="", encoding="utf-8") as in_fh, output_handle(out_file) as out_fh:
        reader = csv.reader(in_fh, delimiter=in_delimiter)
        writer = csv.writer(out_fh, delimiter=out_delimiter)
        count = 0
        for row in reader:
            writer.writerow(row)
            count += 1
    sys.stderr.write(f"Converted {count} rows from {informat} to {outformat}\n")


def convert(input_file: str, informat: str, outformat: str, out_file: str | None) -> None:
    """Dispatch conversion based on input/output format types."""
    informat_lower = informat.lower()
    outformat_lower = outformat.lower()
    if informat_lower not in TABLE_TYPES | SEQUENCE_TYPES:
        raise ValueError(f"Unsupported input format: {informat}")
    if outformat_lower not in TABLE_TYPES | SEQUENCE_TYPES:
        raise ValueError(f"Unsupported output format: {outformat}")
    if informat_lower in SEQUENCE_TYPES:
        seqio_convert(input_file, informat_lower, outformat_lower, out_file)
    elif outformat_lower in TABLE_TYPES:
        table_to_table(input_file, informat_lower, outformat_lower, out_file)
    else:
        table_to_fasta(input_file, informat_lower, outformat_lower, out_file)


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert between bioinformatics file formats")
    parser.add_argument("--input", required=True, help="Input file path")
    parser.add_argument("--informat", required=True, help="Input file format (e.g. fasta, fastq, genbank, csv, tsv)")
    parser.add_argument("--outformat", required=True, help="Output file format (e.g. fasta, fastq, csv, tsv, genbank)")
    parser.add_argument("--out", help="Output file path (defaults to stdout)")
    args = parser.parse_args(argv)
    try:
        convert(args.input, args.informat, args.outformat, args.out)
    except Exception as exc:
        sys.exit(f"Error during conversion: {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
