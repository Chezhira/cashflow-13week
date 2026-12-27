from datetime import date, timedelta

import pandas as pd
import pytest

from cashflow_13week.cli import reconcile


def test_full_horizon():
    start = date(2026, 1, 5)
    df = pd.DataFrame(
        [
            dict(
                week_start=(start + timedelta(weeks=i)).isoformat(),
                entity="A",
                currency="USD",
                opening=i,
                receipts=2,
                payments=1,
                closing=i + 1,
            )
            for i in range(13)
        ]
    )
    assert reconcile(df, start).closing.iloc[-1] == 13
    for key, bad in [
        ("closing", "13.01"),
        ("currency", "TZS"),
        ("opening", 10),
        ("week_start", ""),
    ]:
        changed = df.astype(object)
        changed.loc[12, key] = bad
        with pytest.raises(ValueError):
            reconcile(changed, start)


def test_run(tmp_path):
    from typer.testing import CliRunner

    from cashflow_13week.cli import app

    start = date(2026, 1, 6)
    frame = pd.DataFrame(
        [
            dict(
                week_start=(start + timedelta(weeks=i)).isoformat(),
                entity="A",
                currency="USD",
                opening=i,
                receipts=2,
                payments=1,
                closing=i + 1,
            )
            for i in range(13)
        ]
    )
    frame.to_csv(tmp_path / "weekly.csv", index=False)
    result = CliRunner().invoke(
        app,
        [
            "run",
            "--week-start",
            str(start),
            "--raw-dir",
            str(tmp_path),
            "--out-dir",
            str(tmp_path),
        ],
    )
    assert result.exit_code == 0
    assert pd.read_csv(tmp_path / "forecast.csv").closing.tolist() == list(range(1, 14))
