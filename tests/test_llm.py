import pytest

from agent import llm


def test_providers_needs_a_key(monkeypatch):
    for var in ("LLM_API_KEY", "BACKUP_LLM_API_KEY"):
        monkeypatch.delenv(var, raising=False)
    with pytest.raises(RuntimeError, match="LLM_API_KEY"):
        llm.providers()


def test_providers_reads_main_and_backup(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "k1")
    monkeypatch.setenv("LLM_MODEL", "m1")
    monkeypatch.setenv("BACKUP_LLM_API_KEY", "k2")
    monkeypatch.setenv("BACKUP_LLM_MODEL", "m2")
    assert [(p.name, p.model) for p in llm.providers()] == [("main", "m1"), ("backup", "m2")]
