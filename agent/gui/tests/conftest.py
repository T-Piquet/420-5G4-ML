import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build" / "python"))

from gui.service import LibraryService  # noqa: E402


@pytest.fixture
def service(tmp_path):
    (tmp_path / "books.txt").write_text("", encoding="utf-8")
    (tmp_path / "users.txt").write_text("", encoding="utf-8")
    return LibraryService(tmp_path)
