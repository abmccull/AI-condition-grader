# Mint Condition (AI Condition Grader)

Mint Condition is a research prototype that estimates the condition of a sports trading card from a photo. A convolutional network maps a card image onto a five-point PSA-style scale (Poor, Very Good, Excellent, Near Mint, Mint). The original project also included a Streamlit demo, a stub AWS Chalice API, training scripts, and a nightly eBay scrape experiment.

This repository is a fork of [rthorst/mint_condition](https://github.com/rthorst/mint_condition). The default branch is `master`. The trained checkpoint and the full image dataset are **not** in git.

## What is in this repo

| Path | Role |
| --- | --- |
| `mintcondition/` | Shared library: preprocessing, prediction, URL safety, logging, crop helpers |
| `front_end/MintCondition.py` | Streamlit demo |
| `api/` | Chalice API (local/dev only; do not deploy from this health-pass branch) |
| `cron/` | Historical nightly scrape/grade job. Importing the module no longer runs it |
| `scripts/` | Training, evaluation, and data-download experiments from 2019–2020 |
| `notes/` | Original lab notes. Some files contain personal contact details; treat them as historical artifacts |
| `docs/AUDIT-2026-12.md` | December 2026 repository health audit |
| `tests/` | Automated tests for core grading logic |

## Requirements

- Python 3.11 or 3.12
- A CPU is enough for tests and the demo. Training historically used a GPU
- The grading checkpoint, if you have it: `models/resnet_62_acc_5_class_torchsave.p`

The checkpoint is not published in this repository. Without it, tests still run because they use a tiny stand-in network. The Streamlit app and API will start far enough to report that the model file is missing.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip

# CPU wheels are smaller and sufficient for development:
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements-dev.txt
```

Optional research extras (training scripts, eBay Finding API, S3):

```bash
pip install -r requirements-research.txt
```

Copy a trusted checkpoint into place, or point at one:

```bash
mkdir -p models
# place resnet_62_acc_5_class_torchsave.p in models/
export MINTCONDITION_MODEL_PATH="$PWD/models/resnet_62_acc_5_class_torchsave.p"
```

Only load checkpoints you trust. `torch.load` has to allow full pickled modules for the original saved models.

## Run the demo

From the repository root, with the virtualenv active:

```bash
cd front_end
streamlit run MintCondition.py
```

Then open the local URL Streamlit prints. You can:

1. Upload a JPG or PNG of a single card
2. Paste an eBay listing URL (`ebay.com` / `ebay.to` only)
3. Enable **Use a random example card** to grade one of the cropped demo photos

The app converts uploads to RGB, resizes to 255×255, and applies ImageNet normalization, matching the original inference path.

## Run the API locally

```bash
cd api
chalice local
```

- `GET /` and `GET /health` report service status
- `GET /grade_url?image_url=<urlencoded public image URL>` grades a downloaded image when the checkpoint is present
- The old path route `/grade_url/{image_url}` is rejected because encoded slashes are unreliable

Do not deploy this service from an unreviewed branch.

## Tests, lint, and typecheck

```bash
ruff check mintcondition tests front_end api cron scripts
mypy mintcondition tests
pytest --cov=mintcondition --cov-report=term-missing
python -m compileall -q mintcondition tests front_end api cron scripts
```

GitHub Actions runs the same install / lint / typecheck / test sequence on pull requests.

## Training and data (historical)

`scripts/download_ebay.py` can rebuild a labeled image set from the eBay Finding API if you supply your own App ID. Do not commit keys. `scripts/train_ml_model.py` trains a ResNet-18 variant; it expects local `data/` and optional S3 access that are not in this repo.

The original notes disagree on dataset size and accuracy. Treat those figures as historical lab notes, not current measurements:

- Training-set size: `[PLACEHOLDER: confirm labeled image count from the original dataset]`
- Held-out accuracy: `[PLACEHOLDER: re-evaluate on a held-out set before quoting a number]`
- Comparison with amateur graders: `[PLACEHOLDER: original experiment CSVs are not in this repository]`

The five-class inference labels used by the app are:

| Index | Label |
| --- | --- |
| 4 | Mint (PSA 9) |
| 3 | Near Mint (PSA 7) |
| 2 | Excellent (PSA 5) |
| 1 | Very Good (PSA 3) |
| 0 | Poor (PSA 1) |

`scripts/train_ml_model.py` historically assigned `MINT=0 … POOR=4`. Confirm the mapping of any recovered checkpoint before serving grades.

## Security notes for developers

- Front-end and cron SQL writes use bound parameters
- Listing and image downloads allow only public HTTP(S) hosts and reject private/loopback addresses
- eBay fetches are limited to eBay listing and image hosts
- Do not commit API keys, `.env` files, or new SQLite logs
- `notes/ebay-api-access` and `api/.chalice/deployed/dev.json` still contain historical account identifiers. They were left in place; rotate any still-live credentials outside this repo

## License and attribution

The upstream project did not include a license file. Ask the original author before redistributing models, data, or a hosted demo.

Original demo GIFs and figures in the repo root (`mint_condition_readme_demo.gif`, `model_figure.png`, `mint_condition_logo.png`) come from the 2020 project.
