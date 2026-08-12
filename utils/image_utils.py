import easyocr
import numpy as np
from PIL import Image


# Load OCR model only once
reader = easyocr.Reader(['en'], gpu=False)


def extract_text_from_image(uploaded_file) -> str:
    """
    Extract text from an uploaded image (JPG, JPEG, PNG).

    Args:
        uploaded_file: Streamlit UploadedFile

    Returns:
        Extracted text as a string.
    """

    if uploaded_file is None:
        return ""

    try:
        image = Image.open(uploaded_file).convert("RGB")

        image_np = np.array(image)

        results = reader.readtext(image_np, detail=0)

        text = "\n".join(results)

        return text.strip()

    except Exception as exc:
        raise RuntimeError(
            f"Failed to extract text from image: {exc}"
        ) from exc