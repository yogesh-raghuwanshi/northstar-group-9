import pytest


@pytest.fixture(autouse=True)
def _isolated_outputs(tmp_path, monkeypatch):
    """Keep test runs out of the real traces/ folder and actions.log."""
    monkeypatch.setattr("northstar_agent.trace.TRACES", tmp_path / "traces")
    monkeypatch.setattr("northstar_agent.tools.ACTIONS_LOG", tmp_path / "actions.log")
