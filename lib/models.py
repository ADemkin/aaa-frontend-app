from pathlib import Path

from easyocr import Reader as Reader

BASE_DIR = Path(__file__).resolve().parent.parent
EASYOCR_DIR = BASE_DIR / ".easyocr"
MODEL_DIR = EASYOCR_DIR / "model"
USER_NETWORK_DIR = EASYOCR_DIR / "user_network"


def get_model() -> Reader:
    return Reader(
        ["en"],
        model_storage_directory=str(MODEL_DIR),
        user_network_directory=str(USER_NETWORK_DIR),
    )
