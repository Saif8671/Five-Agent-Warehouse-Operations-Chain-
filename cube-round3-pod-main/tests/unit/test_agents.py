"""Unit tests for all five Warehouse Fulfilment Chain agents."""
from __future__ import annotations

import pytest

from agents.pack import app as pack_app
from agents.prep import app as prep_app
from agents.receiving import app as receiving_app
from agents.recovery import app as recovery_app
from agents.returns import app as returns_app
from shared.utils.schema import errors
from tests.conftest import make_input


def _case(cases: list[dict], **match) -> dict:
    return next(c for c in cases if all(c.get(k) == v for k, v in match.items()))


def test_receiving_agent_replay_and_tenancy(cases):
    case = _case(cases, unit_id="UNIT-0014")
    out = receiving_app.handle(make_input("receiving", case))
    assert out["stage"] == "receiving"
    assert out["status"] == "completed"
    assert errors("agent-output", out) == []

    wrong_org = {**case, "org_id": "org_unknown"}
    with pytest.raises(LookupError):
        receiving_app.handle(make_input("receiving", wrong_org))


def test_prep_agent_replay_and_rules(cases):
    case = _case(cases, unit_id="UNIT-0014")
    out = prep_app.handle(make_input("prep", case))
    assert out["stage"] == "prep"
    assert out["status"] == "completed"
    assert out["verdict"] == "PASS"
    assert errors("agent-output", out) == []

    # Deterministic rules engine: low-confidence observation must yield UNCERTAIN
    prod = {"sku": "SKU-TEST", "expected_fnsku": "X001", "requires_polybag": True,
            "has_expiry": False, "is_fragile": False, "cover_original_barcode": True,
            "required_handling_marks": []}
    checks = prep_app.evaluate(prod, {"available": False, "photo_quality": [], "observations": []}, [])
    assert checks and all(c["verdict"] == "UNCERTAIN" for c in checks)

    wrong_org = {**case, "org_id": "org_unknown"}
    with pytest.raises(LookupError):
        prep_app.handle(make_input("prep", wrong_org))


def test_pack_agent_replay_and_rules(cases):
    case = _case(cases, route="mfn")
    out = pack_app.handle(make_input("pack", case))
    assert out["stage"] == "pack"
    assert out["status"] == "completed"
    assert out["evidence"]["decision"]["outcome"] in ("seal", "stop_and_fix", "pending_review")
    assert errors("agent-output", out) == []

    # Deterministic rules engine: missing photo assessment yields UNCERTAIN
    res = pack_app._evaluate([{"sku": "SKU-1", "qty": 1}], None)
    assert res["verdict"] == "UNCERTAIN"

    wrong_org = {**case, "org_id": "org_unknown"}
    with pytest.raises(LookupError):
        pack_app.handle(make_input("pack", wrong_org))


def test_returns_agent_replay_and_tenancy(cases):
    case = _case(cases, unit_id="UNIT-0014")
    out = returns_app.handle(make_input("returns", case))
    assert out["stage"] == "returns"
    assert out["status"] == "completed"
    assert errors("agent-output", out) == []

    wrong_org = {**case, "org_id": "org_unknown"}
    with pytest.raises(LookupError):
        returns_app.handle(make_input("returns", wrong_org))


def test_recovery_agent_evidence_and_tenancy(cases):
    case = _case(cases, unit_id="UNIT-0014")
    prep_ev = prep_app.handle(make_input("prep", case))["evidence"]
    out = recovery_app.handle(make_input("recovery", case, previous=[prep_ev]))
    assert out["stage"] == "recovery"
    assert out["status"] == "completed"
    assert out["evidence"]["payload"]["claimable_usd"] > 0
    assert errors("agent-output", out) == []

    wrong_org = {**case, "org_id": "org_unknown"}
    with pytest.raises(LookupError):
        recovery_app.handle(make_input("recovery", wrong_org))
