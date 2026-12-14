from pathlib import Path

from PIL import Image

from photo_sorter import apply as ap


def _shoot(tmp: Path):
    for name in ("a.jpg", "b.jpg", "c.jpg"):
        Image.new("RGB", (8, 8)).save(tmp / name)
    index = {"photos": [
        {"file": "a.jpg", "decision": "keep"},
        {"file": "b.jpg", "decision": "reject"},
        {"file": "c.jpg", "decision": "unsorted"},
    ]}
    return index


def test_plan_and_apply_copies_without_touching_originals(tmp_path):
    index = _shoot(tmp_path)
    plan = ap.build_plan(tmp_path, index)
    assert plan.counts == {"keep": 1, "reject": 1, "unsorted": 1}
    assert ap.apply_plan(plan) == 2
    assert (tmp_path / "Keep" / "a.jpg").exists()
    assert (tmp_path / "Reject" / "b.jpg").exists()
    assert not (tmp_path / "Keep" / "c.jpg").exists()
    assert (tmp_path / "a.jpg").exists() and (tmp_path / "b.jpg").exists()


def test_apply_never_overwrites(tmp_path):
    index = _shoot(tmp_path)
    plan = ap.build_plan(tmp_path, index)
    ap.apply_plan(plan)
    assert ap.apply_plan(plan) == 0


def test_set_decision_rejects_unknown_value(tmp_path):
    index = _shoot(tmp_path)
    try:
        ap.set_decision(index, "a.jpg", "delete")
    except ValueError:
        return
    raise AssertionError("expected ValueError")
