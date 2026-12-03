from pathlib import Path
from kaggle.api.kaggle_api_extended import KaggleApi

# repo root = parent of src
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

DATA_DIR.mkdir(exist_ok=True)

api = KaggleApi()
api.authenticate()

api.dataset_download_files(
    'domingosdeeularia/processed',
    path = str(DATA_DIR),
    unzip = True,
)

print(f'Dataset downloaded to {DATA_DIR}')