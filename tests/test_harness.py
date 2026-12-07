import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

import harness
from context import count_tokens

ROOT = Path(__file__).resolve().parent.parent


def run(*args):
    return subprocess.run(
        [sys.executable, str(ROOT / "harness.py"), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def _rec(tokens):
    row = {"accuracy": 1.0, "survival": 1.0, "mean_tokens": tokens}
    return {"rows": [dict(row, config="full"), dict(row, config="none", accuracy=0.0)]}


TH = {"full": {"min_accuracy": 0.9, "min_survival": 0.9}, "min_accuracy_gain_over_none": 0.5, "max_tokens": 130}


def test_gate_flags_a_token_ceiling_breach_and_passes_a_clean_run():
    assert any("tokens" in b for b in harness.gate(_rec(999), TH))
    assert harness.gate(_rec(100), TH) == []


def test_cassette_key_is_sha256_of_prompt_and_params():
    expect = hashlib.sha256(b'p\x00{"a":1}').hexdigest()
    assert harness.cassette_key("p", {"a": 1}) == expect
    assert harness.cassette_key("p", {"a": 2}) != expect


def test_cassette_miss_fails_closed():
    with pytest.raises(harness.CassetteMiss):
        harness.Cassette({}).get("p", {})


def test_stub_answers_only_from_context():
    q = "\n\nQuestion: What is the refund limit for ACME-1?"
    assert harness.stub_solve("nothing relevant here" + q) == "UNKNOWN"
    ctx = "Record: the refund limit for ACME-1 is 450 units."
    assert harness.stub_solve(ctx + q) == "450"


def test_every_config_stays_within_budget():
    task = harness.make_task(0)
    for cfg in harness.CONFIGS.values():
        text, _ = harness.build_context(task, cfg)
        assert count_tokens(text) <= harness.BUDGET


def test_full_beats_none_on_live_stub():
    rec = harness.evaluate(lambda p, params: harness.stub_solve(p))
    rows = {r["config"]: r for r in rec["rows"]}
    assert rows["full"]["correct"] > rows["none"]["correct"]
    assert rows["full"]["survived"] > rows["none"]["survived"]


def test_selftest_is_five_of_five():
    r = run("--selftest")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "selftest 5/5" in r.stdout


def test_receipt_is_byte_identical_across_runs(tmp_path):
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    assert run("run", "--receipt", str(a)).returncode == 0
    assert run("run", "--receipt", str(b)).returncode == 0
    assert a.read_bytes() == b.read_bytes() and a.stat().st_size > 0


def test_gate_exits_1_on_threshold_breach(tmp_path):
    th = json.loads((ROOT / "thresholds.json").read_text())
    th["full"]["min_accuracy"] = 1.01
    p = tmp_path / "t.json"
    p.write_text(json.dumps(th))
    r = run("run", "--thresholds", str(p), "--receipt", str(tmp_path / "r.json"))
    assert r.returncode == 1
    assert "GATE RED" in r.stdout


def test_missing_cassette_fails_closed(tmp_path):
    empty = tmp_path / "c.json"
    empty.write_text("{}")
    r = run("run", "--cassette", str(empty), "--receipt", str(tmp_path / "r.json"))
    assert r.returncode == 2


def test_readme_generated_blocks_are_a_fixed_point():
    import regen
    readme = (ROOT / "README.md").read_text()
    assert regen.render(readme, regen.blocks()) == readme
