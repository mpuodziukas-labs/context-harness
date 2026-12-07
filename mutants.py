"""Mutation check: plant one defect in a scratch copy, the tests must go RED. A control copy must pass first.
A mutant that hangs past TIMEOUT counts as killed. Exits 1 if any mutant stays alive or a pattern stops matching once."""
import pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent
TIMEOUT = 60
C, H = "context.py", "harness.py"
# (name, file, text to remove, text to put in)
MUTANTS = [
    ("pack: ignores the budget", C, "if used + c <= budget:", "if True:"),
    ("pack: pinned overflow no longer raises", C, "    if used > budget:\n        raise BudgetError", "    if False:\n        raise BudgetError"),
    ("order: best items not at both edges", C, "(front if n % 2 == 0 else back)", "(front if True else back)"),
    ("compress: sentences with facts are dropped", C, "if not protected_facts(sents[n]):", "if True:"),
    ("compress: negation not protected", C, "|never|cannot|without|none)", "|cannot|without|none)"),
    ("dedupe: keeps the older copy", C, "(i.pinned, i.ts) > (items[best[k]].pinned", "(i.pinned, i.ts) < (items[best[k]].pinned"),
    ("drop_stale: drops pinned items", C, "i.pinned or now - i.ts <= max_age", "now - i.ts <= max_age"),
    ("fence: untrusted text not wrapped", C, "if fence and not item.trusted:", "if False:"),
    ("fence: closing marker not escaped", C, '.replace("[/DATA]", "[/ DATA]")', ""),
    ("cassette: a miss returns an empty answer", H, "            raise CassetteMiss(key)\n        return self.data[key]", "            return ''\n        return self.data[key]"),
    ("gate: accuracy floor inverted", H, 'f["accuracy"] < th["full"]["min_accuracy"]', 'f["accuracy"] > th["full"]["min_accuracy"]'),
    ("gate: token ceiling ignored", H, 'if r["mean_tokens"] > th["max_tokens"]:', "if False:"),
]


def pytest_rc(tree):
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"],
                           cwd=tree, capture_output=True, timeout=TIMEOUT,
                           env={"PYTHONDONTWRITEBYTECODE": "1", "PATH": "/usr/bin:/bin"})
    except subprocess.TimeoutExpired:
        return 124
    return r.returncode


def fresh(tmp, name):
    dst = pathlib.Path(tmp) / name
    shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", ".verify-out"))
    return dst


def main():
    killed = 0
    with tempfile.TemporaryDirectory() as tmp:
        if pytest_rc(fresh(tmp, "control")) != 0:
            print("control FAIL: the unmodified tests do not pass")
            return 1
        print("control 1/1 test run passes unmodified")
        for i, (name, f, old, new) in enumerate(MUTANTS):
            tree = fresh(tmp, f"m{i}")
            src = (tree / f).read_text()
            if src.count(old) != 1:
                print(f"mutant {name}: pattern matched {src.count(old)} times, want 1")
                return 1
            (tree / f).write_text(src.replace(old, new))
            red = pytest_rc(tree) != 0
            killed += red
            print(f"{'RED ' if red else 'LIVE'} {name}")
    print(f"mutants killed {killed}/{len(MUTANTS)}")
    return 0 if killed == len(MUTANTS) else 1


if __name__ == "__main__":
    sys.exit(main())
