import importlib
import os

import pytest

from app.core.config import get_settings


def test_invalid_database_configuration_raises(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "unsupported-driver://missing")
    get_settings.cache_clear()

    import app.database.database as database_module

    with pytest.raises(RuntimeError, match="Database configuration error"):
        importlib.reload(database_module)

    monkeypatch.delenv("DATABASE_URL", raising=False)
    get_settings.cache_clear()
