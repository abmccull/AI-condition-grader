"""Tests for checkpoint discovery."""

from __future__ import annotations

import pytest
import torch
from mintcondition.model import ModelNotFoundError, load_model, resolve_model_path


def test_resolve_model_path_missing(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("MINTCONDITION_MODEL_PATH", raising=False)
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ModelNotFoundError, match="No grading model"):
        resolve_model_path()


def test_load_model_from_explicit_checkpoint(tmp_path, grade_model) -> None:
    checkpoint = tmp_path / "tiny.pt"
    torch.save(grade_model, checkpoint)
    loaded = load_model(checkpoint)
    assert loaded.training is False
