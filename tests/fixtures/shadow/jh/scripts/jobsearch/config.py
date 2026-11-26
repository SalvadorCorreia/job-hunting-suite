"""Stub of job-hunter's scan config for the shadow-run tests."""
from types import SimpleNamespace


def load(vault):
    return SimpleNamespace(vault=vault, exclude_title_words=["senior"])
