"""Ensure maintained Python sources compile."""

from __future__ import annotations

import py_compile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = [
    ROOT / "front_end" / "MintCondition.py",
    ROOT / "cron" / "cron.py",
    ROOT / "api" / "app.py",
    ROOT / "api" / "query.py",
    ROOT / "scripts" / "download_ebay.py",
    ROOT / "scripts" / "train_ml_model.py",
    ROOT / "scripts" / "test_ml_model.py",
    ROOT / "scripts" / "plot_learning_curve.py",
    ROOT / "scripts" / "score_humans_exp1.py",
    ROOT / "scripts" / "score_humans_exp2.py",
    ROOT / "scripts" / "score_human_exp2.py",
]


def test_python_sources_compile() -> None:
    for path in SOURCES:
        py_compile.compile(str(path), doraise=True)
