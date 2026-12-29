"""Streamlit front end for Mint Condition card grading."""

from __future__ import annotations

import sys
import time
from io import BytesIO
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import streamlit as st

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mintcondition.ebay import download_listing_image
from mintcondition.http import UnsafeURLError
from mintcondition.logging_db import connect, init_frontend_log, log_error, log_event
from mintcondition.model import ModelNotFoundError, load_model
from mintcondition.predict import predict_image
from mintcondition.preprocess import load_rgb_image
from mintcondition.saliency import get_saliency_map

FRONTEND_DIR = Path(__file__).resolve().parent
# Write new events to a gitignored local database so the committed historical
# log.sql file is left unchanged.
LOG_PATH = FRONTEND_DIR / "log.local.sql"
DEMO_CARDS_DIR = FRONTEND_DIR / "cropped_demo_cards"
FILE_TYPES = ["png", "jpg", "jpeg"]


@st.cache_resource(show_spinner="Loading grading model...")
def get_model():
    return load_model()


def get_log_connection():
    conn = connect(LOG_PATH)
    init_frontend_log(conn)
    return conn


def render_sidebar() -> dict[str, bool]:
    st.sidebar.markdown("### Advanced Options")
    options = {
        "add_watermark": st.sidebar.checkbox("Add watermark to verify grade", value=False),
        "display_confidence": st.sidebar.checkbox("Show how confident the model is", value=False),
        "use_random_card": st.sidebar.checkbox("Use a random example card", value=False),
        "show_saliency_map": st.sidebar.checkbox("See what the model sees! (beta)", value=False),
    }
    st.sidebar.markdown(
        """
### How To Price Your Card

After your card is graded, search historical auction listings for similar cards.
Paid price guides can also help. This app does not estimate a cash value.
"""
    )
    st.sidebar.markdown(
        """
### How MintCondition Works

MintCondition uses a convolutional neural network trained on photos of
professionally graded trading cards. Treat the result as an automated estimate,
not a substitute for a professional grading service.
"""
    )
    st.sidebar.markdown(
        """
### Can MintCondition Be Wrong?

Yes. Use a sharp, well-lit photo of a single card in vertical orientation.
The model can still miss defects, and it cannot tell whether a card was
altered to look better.
"""
    )
    st.sidebar.markdown(
        """
### Contact

The original developer is Robert Thorstad. See the project README for repository
and setup details.
"""
    )
    return options


def pick_demo_card() -> Path:
    filenames = sorted(path.name for path in DEMO_CARDS_DIR.iterdir() if path.is_file())
    if not filenames:
        raise FileNotFoundError("No demo cards are available in cropped_demo_cards/")
    chosen = np.random.choice(filenames)
    return DEMO_CARDS_DIR / str(chosen)


def resolve_input_image(uploaded_file, ebay_url: str, use_random_card: bool):
    if use_random_card:
        return pick_demo_card(), "demo"
    if uploaded_file is not None:
        return BytesIO(uploaded_file.getvalue()), "file"
    if ebay_url.strip():
        return download_listing_image(ebay_url.strip()), "ebay"
    return None, None


def render_prediction(model, image_source, options: dict[str, bool]) -> str:
    grade_index, grade_label, confidence = predict_image(model, image_source)
    st.markdown(f"# Grade: {grade_label}")

    display_image = load_rgb_image(image_source)
    fig, ax = plt.subplots()
    if options["show_saliency_map"]:
        image_np, saliency_map = get_saliency_map(model, image_source, grade_index)
        heatmap = sns.heatmap(saliency_map, alpha=0.8, linewidths=0, cbar=False, ax=ax)
        heatmap.imshow(image_np)
        ax.set_title(f"Saliency map for {grade_label}")
    else:
        ax.imshow(display_image)
        ax.set_title(f"Grade: {grade_label}")
    ax.axis("off")

    if options["add_watermark"]:
        ax.annotate(
            xy=(0, 0.5),
            text=f"{grade_label}\nVerified by MintCondition",
            alpha=0.5,
            color="white",
            size=16,
            xycoords="axes fraction",
        )

    if options["display_confidence"]:
        st.markdown(f"# Confidence: {confidence:.1f}%")
        st.markdown("Low confidence? Try uploading a different image.")

    st.pyplot(fig)
    plt.close(fig)
    return grade_label


def main() -> None:
    st.set_page_config(page_title="MintCondition", layout="centered")
    st.title("MintCondition")
    st.markdown("## Use AI to grade the condition of a trading card")
    st.caption("Upload a photo, paste an eBay listing URL, or try a demo card.")

    options = render_sidebar()

    try:
        model = get_model()
    except ModelNotFoundError as exc:
        st.error(
            "The grading model file is not in this checkout. "
            "Add the trained weights and reload the app."
        )
        st.code(str(exc))
        st.stop()
    except Exception:
        st.error(
            "The grading model could not be loaded. "
            "Confirm the checkpoint is a trusted local file and reload the app."
        )
        st.stop()

    uploaded_file = st.file_uploader(
        "Option 1: Upload a picture of the card",
        type=FILE_TYPES,
        help="JPG or PNG photos of a single card work best.",
    )
    ebay_url = st.text_input(
        "Option 2: eBay auction URL",
        placeholder="https://www.ebay.com/itm/...",
        help="Only eBay listing URLs are fetched.",
    )

    conn = get_log_connection()
    try:
        image_source, upload_format = resolve_input_image(
            uploaded_file, ebay_url, options["use_random_card"]
        )
    except (UnsafeURLError, ValueError) as exc:
        st.error("Sorry, that listing URL could not be used.")
        st.caption(str(exc))
        return
    except Exception:
        st.error("Sorry, we can't retrieve an image from that URL.")
        return

    if image_source is None:
        st.info("Upload a card photo, paste an eBay URL, or enable a random example card.")
        return

    try:
        grade_label = render_prediction(model, image_source, options)
        log_event(
            conn,
            time_utc=time.time(),
            upload_format=upload_format or "file",
            ebay_url=ebay_url.strip() or None,
            grade_assigned=grade_label,
        )
    except Exception as exc:
        st.error(
            "There was an error processing the picture. Try a different photo. "
            "JPG or PNG images of a single card in color work best."
        )
        log_error(conn, time_utc=time.time(), stack_trace=str(exc))


if __name__ == "__main__":
    main()
