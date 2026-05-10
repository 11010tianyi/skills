#!/usr/bin/env python3
"""
fetch_sequence.py
-------------------

Retrieve nucleotide or protein sequences from the NCBI Entrez service and write
them to a FASTA file.  This script uses Biopython’s `Entrez` API.  You must
provide your email address to comply with NCBI’s usage policy.  Multiple
accessions may be provided as a comma‑separated list.

Example:

    python3 fetch_sequence.py \
        --accessions NM_000546,NM_001256799 \
        --db nucleotide \
        --out tp53.fasta \
        --email user@example.com

If no output file is specified, the sequences are printed to standard output.
Use the `--delay` option to insert a delay between requests when fetching
many accessions.
"""

import argparse
import os
import sys
import time
from typing import List, Iterable

try:
    from Bio import Entrez
except ImportError as exc:
    sys.exit(
        "Biopython is required to run this script. Install it with 'pip install biopython'."
    )


def fetch_fasta(accession: str, db: str, rettype: str = "fasta") -> Iterable[str]:
    """Fetch a single accession from NCBI Entrez and return the FASTA text lines.

    Parameters
    ----------
    accession : str
        The accession identifier (e.g. 'NM_000546').
    db : str
        The database to query ('nucleotide' or 'protein').
    rettype : str
        The return type.  Defaults to 'fasta'.

    Returns
    -------
    Iterable[str]
        Lines of the FASTA response.
    """
    try:
        with Entrez.efetch(db=db, id=accession, rettype=rettype, retmode="text") as handle:
            for line in handle:
                yield line
    except Exception as exc:
        raise RuntimeError(f"Failed to fetch {accession} from {db}: {exc}")


def write_sequences(accessions: List[str], db: str, out_handle, rettype: str = "fasta", delay: float = 0.3) -> None:
    """Fetch and write a series of accessions.

    Inserts a short delay between requests to be polite to NCBI servers.

    Parameters
    ----------
    accessions : List[str]
        List of accession IDs to fetch.
    db : str
        Database name.
    out_handle : file-like
        Handle to write output FASTA data.
    delay : float
        Seconds to wait between requests.
    """
    if not accessions:
        raise ValueError("At least one accession is required")
    for idx, acc in enumerate(accessions, start=1):
        sys.stderr.write(f"Fetching {acc} ({idx}/{len(accessions)})...\n")
        wrote_line = False
        last_line = ""
        for line in fetch_fasta(acc, db=db, rettype=rettype):
            wrote_line = True
            last_line = line
            out_handle.write(line)
        if not wrote_line:
            raise RuntimeError(f"NCBI returned no data for {acc}")
        if not last_line.endswith("\n"):
            out_handle.write("\n")
        if idx < len(accessions) and delay > 0:
            time.sleep(delay)


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fetch sequences from NCBI Entrez.")
    parser.add_argument(
        "--accessions",
        required=True,
        help="Comma‑separated list of accession IDs (e.g. NM_000546,NM_001256799)",
    )
    parser.add_argument(
        "--db",
        default="nucleotide",
        choices=["nucleotide", "protein"],
        help="Database to query (default: nucleotide)",
    )
    parser.add_argument(
        "--rettype",
        default="fasta",
        help="Return type (default: fasta)",
    )
    parser.add_argument(
        "--out",
        help="Output FASTA file.  If omitted, writes to stdout.",
    )
    parser.add_argument(
        "--email",
        help="Your email address for NCBI Entrez. Falls back to NCBI_EMAIL.",
    )
    parser.add_argument(
        "--api-key",
        help="Optional NCBI API key. Falls back to NCBI_API_KEY.",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.3,
        help="Delay between requests in seconds (default: 0.3)",
    )
    args = parser.parse_args(argv)

    accessions = [acc.strip() for acc in args.accessions.split(",") if acc.strip()]
    email = args.email or os.environ.get("NCBI_EMAIL")
    if not email:
        sys.exit("NCBI email is required. Pass --email or set NCBI_EMAIL.")
    Entrez.email = email
    api_key = args.api_key or os.environ.get("NCBI_API_KEY")
    if api_key:
        Entrez.api_key = api_key

    try:
        if args.out:
            with open(args.out, "w", encoding="utf-8") as out_handle:
                write_sequences(accessions, args.db, out_handle, rettype=args.rettype, delay=args.delay)
        else:
            write_sequences(accessions, args.db, sys.stdout, rettype=args.rettype, delay=args.delay)
    except Exception as exc:
        sys.exit(f"Failed to fetch sequences: {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
