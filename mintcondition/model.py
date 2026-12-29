"""Locate and load the serialized grading model."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import torch

DEFAULT_MODEL_CANDIDATES = (
    Path("models") / "resnet_62_acc_5_class_torchsave.p",
    Path("models") / "resnet_62_acc_torchsave.p",
    Path("models") / "cloud_model.p",
)


class ModelNotFoundError(FileNotFoundError):
    """Raised when no grading checkpoint is available on disk."""


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def resolve_model_path(explicit_path: str | Path | None = None) -> Path:
    """Return the first existing checkpoint path.

    Search order:
    1. explicit_path argument
    2. MINTCONDITION_MODEL_PATH environment variable
    3. well-known files under <repo>/models and ./models
    """
    candidates: list[Path] = []
    if explicit_path is not None:
        candidates.append(Path(explicit_path))
    env_path = os.environ.get("MINTCONDITION_MODEL_PATH")
    if env_path:
        candidates.append(Path(env_path))

    roots = [repo_root(), Path.cwd(), Path.cwd().parent]
    for candidate in DEFAULT_MODEL_CANDIDATES:
        for root in roots:
            candidates.append((root / candidate).resolve())
            candidates.append((root / candidate.name).resolve())

    seen: set[Path] = set()
    for path in candidates:
        resolved = path.expanduser()
        if resolved in seen:
            continue
        seen.add(resolved)
        if resolved.is_file():
            return resolved

    searched = ", ".join(str(path) for path in list(seen)[:8])
    raise ModelNotFoundError(
        "No grading model checkpoint found. Place the trained weights at "
        "models/resnet_62_acc_5_class_torchsave.p or set MINTCONDITION_MODEL_PATH. "
        f"Searched: {searched}"
    )


def load_model(explicit_path: str | Path | None = None, map_location: str = "cpu") -> Any:
    """Load a trusted local checkpoint onto CPU by default.

    Full pickled models from the original project require weights_only=False.
    Only load checkpoints you trust.
    """
    model_path = resolve_model_path(explicit_path)
    try:
        model = torch.load(model_path, map_location=torch.device(map_location), weights_only=False)
    except TypeError:
        model = torch.load(model_path, map_location=torch.device(map_location))
    if hasattr(model, "eval"):
        model.eval()
    return model
