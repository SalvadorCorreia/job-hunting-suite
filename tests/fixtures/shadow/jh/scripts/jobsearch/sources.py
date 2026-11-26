"""Stub sources: fictional postings only."""
from types import SimpleNamespace


def alpha(cfg):
    return [SimpleNamespace(title="Security Engineer", company="Examplo Lda", url="https://www.example.org/jobs/1/?utm=x",
                            location="Springfield")], []


def broken(cfg):
    raise RuntimeError("feed down")


SOURCES = {"alpha": alpha, "broken": broken}
