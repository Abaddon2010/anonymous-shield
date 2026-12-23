"""Isola os testes da pasta real do usuário e do sistema."""
import os
import sys
import tempfile

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_home = tempfile.mkdtemp(prefix="anonshield-test-")
for _var in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_RUNTIME_DIR"):
    os.environ[_var] = _home


@pytest.fixture(scope="session", autouse=True)
def _qapp():
    """Uma QApplication viva a sessão toda: recriá-la derruba o Qt (segfault)."""
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    yield app
