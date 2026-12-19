"""Consistency checks without downloading data or reopening the test experiment."""
import json
from pathlib import Path
import re

import pytest

from scripts.package_submission import personalize
from src.evaluate import digest
from src.protocol import read_rows


ROOT = Path(__file__).resolve().parents[1]


def test_frozen_sources():
    for split in ("validation", "test"):
        run = json.loads((ROOT / "results" / split / "run.json").read_text(encoding="utf-8"))
        sig = run["signature"]
        assert digest(ROOT / "split.csv") == sig["split_hash"]
        for name, expected in sig["modules"].items():
            assert digest(ROOT / "src" / (name + ".py")) == expected


def test_report_pairs():
    report = (ROOT / "reports/report.md").read_text(encoding="utf-8")
    rows = read_rows(ROOT / "results/test/per_record.csv")
    for d in (20, 40, 60):
        pairs = []
        for n in (6, 12, 20):
            hits = sorted((r["record_id"], float(r["delta_dice"])) for r in rows
                          if r["method"] == "A1_15" and int(r["cell_density"]) == d
                          and int(r["cell_snr"]) == n)
            assert len(hits) == 2
            pairs.append(" и ".join(f"{delta:.4f}".replace(".", ",") for _, delta in hits))
        assert f"| {d} | " + " | ".join(pairs) + " |" in report


def test_report_links():
    for path in [*ROOT.glob("*.md"), *(ROOT / "reports").glob("*.md")]:
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if not link.startswith(("https://", "http://", "#")):
                assert (path.parent / link.split("#")[0]).exists(), (path, link)


def test_local_roster():
    roster = dict(group="Group-1", submitter=4, members=["Alpha", "Beta", "Gamma", "Delta"])
    sample = "**Основной результат.**" + "".join(f"| № {i} |" for i in range(1, 5))
    result = personalize(sample, roster)
    for i, member in enumerate(roster["members"], 1):
        assert f"№ {i} · {member} |" in result
    assert "Ответственный за сдачу — Delta" in result
    with pytest.raises(ValueError):
        personalize(sample, dict(roster, submitter=0))
    with pytest.raises(ValueError):
        personalize(sample, dict(roster, members=["Alpha"] * 4))
