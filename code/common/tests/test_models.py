"""models.json: which file is used, and what a role changes."""

import json

import pytest

from frugalai_common import models


def _write(folder, name, data):
    path = folder / name
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_the_shared_file_names_all_three_roles(monkeypatch):
    monkeypatch.delenv("FRUGALAI_MODELS", raising=False)
    for role in models.ROLES:
        assert models.role(role)["model"]


def test_a_project_file_and_then_the_variable_win(tmp_path, monkeypatch):
    monkeypatch.delenv("FRUGALAI_MODELS", raising=False)
    _write(tmp_path, "models.json", {"answering": {"model": "mine"}})
    assert models.role("answering", tmp_path) == {"model": "mine"}
    monkeypatch.setenv("FRUGALAI_MODELS", str(_write(tmp_path, "other.json", {"answering": {"model": "named"}})))
    assert models.role("answering", tmp_path) == {"model": "named"}
    assert models.role("reasoning", tmp_path) == {}


def test_a_section_that_is_not_a_server_is_left_alone(tmp_path, monkeypatch):
    monkeypatch.setenv("FRUGALAI_MODELS", str(_write(tmp_path, "m.json", {"answering": {"model": "new"}})))
    assert models.apply({"kind": "fake", "model": "old"}, "answering")["model"] == "old"
    assert models.apply({"kind": "http", "model": "old"}, "answering")["model"] == "new"
    with pytest.raises(ValueError):
        models.role("thinking")
