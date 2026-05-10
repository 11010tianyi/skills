#!/usr/bin/env python3
"""
expression_stats.py
-------------------

Compute summary statistics and optional correlation matrices for gene expression
matrices.  The input should be a tab‑ or comma‑delimited file where the first
column contains gene identifiers and subsequent columns contain numeric
expression values for each sample.  The script outputs a table of per‑gene
statistics and, optionally, a correlation matrix of samples.

Example:

    python3 expression_stats.py --input expression.tsv --correlations --out stats.tsv

"""

import argparse
from pathlib import Path
import sys
from typing import List

try:
    import pandas as pd
except ImportError:
    sys.exit("pandas is required. Install it with 'pip install pandas'.")


def load_expression(path: str) -> pd.DataFrame:
    """Load expression data from TSV/CSV and return a DataFrame.

    The first column is treated as the row index (gene IDs).
    """
    df = pd.read_csv(path, sep=None, engine="python", header=0, index_col=0)
    if df.empty or df.shape[1] == 0:
        raise ValueError("Expression matrix must contain genes as rows and samples as columns")
    df = df.apply(pd.to_numeric, errors="coerce")
    return df


def compute_statistics(df: pd.DataFrame) -> pd.DataFrame:
    """Compute mean, median, standard deviation and coefficient of variation per gene."""
    stats = pd.DataFrame(index=df.index)
    stats["mean"] = df.mean(axis=1)
    stats["median"] = df.median(axis=1)
    stats["std"] = df.std(axis=1)
    stats["non_missing"] = df.count(axis=1)
    stats["cv"] = stats["std"] / stats["mean"].replace(0, pd.NA)
    return stats


def compute_correlations(df: pd.DataFrame) -> pd.DataFrame:
    """Compute Pearson correlation matrix between samples."""
    return df.corr(method="pearson")


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compute statistics on gene expression data")
    parser.add_argument("--input", required=True, help="Input expression matrix (TSV/CSV)")
    parser.add_argument("--out", help="Output file for statistics (TSV)")
    parser.add_argument(
        "--correlations",
        action="store_true",
        help="Also compute and output sample correlation matrix to <out>_correlations.tsv",
    )
    args = parser.parse_args(argv)
    try:
        df = load_expression(args.input)
    except Exception as exc:
        sys.exit(f"Failed to load expression file: {exc}")
    stats = compute_statistics(df)
    if args.out:
        stats.to_csv(args.out, sep="\t")
    else:
        stats.to_csv(sys.stdout, sep="\t")
    if args.correlations:
        cor = compute_correlations(df)
        if args.out:
            out_path = Path(args.out)
            cor_file = out_path.with_name(f"{out_path.stem}_correlations.tsv")
        else:
            input_path = Path(args.input)
            cor_file = input_path.with_name(f"{input_path.stem}_correlations.tsv")
        cor.to_csv(cor_file, sep="\t")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
