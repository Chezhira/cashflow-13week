from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pandas as pd
import typer
from rich import print

app = typer.Typer(add_completion=False)


@app.command()
def hello():
    """Sanity check: confirm CLI is installed and runnable."""
    print("[bold green]cashflow-13week is installed and ready.[/bold green]")


@app.command()
def run(
    week_start: str = typer.Option(
        ..., help="Week 1 start date (YYYY-MM-DD). Example: 2026-01-06"
    ),
    raw_dir: Path = typer.Option(Path("data/raw"), help="Input folder"),
    out_dir: Path = typer.Option(Path("data/curated"), help="Output folder"),
):
    """Prototype. Read weekly.csv with 13 weeks for one entity and currency."""
    source = pd.read_csv(raw_dir / "weekly.csv", dtype=str, keep_default_na=False)
    forecast = reconcile(source, date.fromisoformat(week_start))
    out_dir.mkdir(parents=True, exist_ok=True)
    forecast.to_csv(out_dir / "forecast.csv", index=False)


def money(raw):
    try:
        value = Decimal(str(raw))
    except InvalidOperation as exc:
        raise ValueError("Invalid cash amount") from exc
    if not value.is_finite() or value.adjusted() > 18 or value.as_tuple().exponent < -2:
        raise ValueError("Expected a finite cash amount in cents")
    return int(value * 100)


def reconcile(frame, start):
    required = {
        "week_start",
        "entity",
        "currency",
        "opening",
        "receipts",
        "payments",
        "closing",
    }
    if set(frame.columns) != required or len(frame) != 13:
        raise ValueError("Supply exactly 13 rows with the weekly cash schema")
    ordered = frame.sort_values("week_start").reset_index(drop=True)
    for field in ("entity", "currency"):
        if (
            ordered[field].isna().any()
            or ordered[field].nunique() != 1
            or not str(ordered[field][0]).strip()
        ):
            raise ValueError("Expected one entity and currency")
    previous = None
    for index, row in ordered.iterrows():
        if row.week_start != (start + timedelta(weeks=index)).isoformat():
            raise ValueError("Weekly dates must be consecutive")
        opening, receipts, payments, closing = map(
            money, (row.opening, row.receipts, row.payments, row.closing)
        )
        if min(receipts, payments) < 0 or (
            previous is not None and previous != opening
        ):
            raise ValueError("Check movement signs and opening balance")
        if opening + receipts - payments != closing:
            raise ValueError("Closing balance does not reconcile")
        previous = closing
    return ordered.assign(reconciled=True)


if __name__ == "__main__":
    app()
