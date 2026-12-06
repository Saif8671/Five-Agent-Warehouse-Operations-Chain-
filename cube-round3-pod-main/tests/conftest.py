import json
import os
from pathlib import Path

import pytest

from orchestration.orchestrator import flow_stages

ROOT = Path(__file__).resolve().parents[1]
AGENTS = flow_stages()  # the stages in this Pod's flow (pod.json)


@pytest.fixture(scope="session")
def cases():
    return json.loads((ROOT / "data/sample/cases.json").read_text())


@pytest.fixture(autouse=True)
def inproc_by_default(monkeypatch, tmp_path):
    """Tests run in-process unless a test opts into HTTP, and isolate INPUT_DIR when no VLM_API_KEY is set."""
    monkeypatch.setenv("ORCH_MODE", "inproc")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    if not (os.environ.get("VLM_API_KEY") or "").strip():
        monkeypatch.setenv("INPUT_DIR", str(tmp_path / "empty_input"))


def applies(stage: str, case: dict) -> bool:
    return {"receiving": True, "recovery": True, "prep": case["route"] == "fba",
            "pack": case["route"] == "mfn", "returns": case["returned"]}[stage]


def make_input(stage: str, case: dict, previous=None, overrides=None) -> dict:
    wf = f"WF-{case['org_id']}-{case['unit_id']}"
    return {"schema_version": "1.0", "request_id": f"{wf}:{stage}", "workflow_id": wf, "stage": stage,
            "subject": {"org_id": case["org_id"], "subject_id": case["unit_id"], "route": case["route"]},
            "inputs": [], "previous_evidence": previous or [], "context": {"overrides": overrides or [], "case": case}}
