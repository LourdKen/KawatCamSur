import os
from pathlib import Path

test_storage = Path(__file__).resolve().parent / "test_storage"
test_storage.mkdir(exist_ok=True)

os.environ["FLET_APP_STORAGE_DATA"] = str(test_storage)

import main
