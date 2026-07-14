"""Shared pytest fixtures."""

import pytest


@pytest.fixture(name="tmpPath")
def tmpPathFixture(tmp_path):
    """Expose pytest tmp_path fixture under camelCase naming for tests."""
    return tmp_path
