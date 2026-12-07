"""Rebuild the generated README blocks from code. Deterministic: tasks are built from fixed indices, replay uses the committed cassette."""
import pathlib, re, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import harness, mutants

README = HERE / "README.md"


def blocks():
    rec = harness.evaluate(harness.Cassette.load(HERE / "cassettes" / "cassettes.json").get)
    rows = ["| mutant | file |", "|---|---|"]
    rows += [f"| {n} | `{f}` |" for n, f, _o, _new in mutants.MUTANTS]
    rows += ["", f"{len(mutants.MUTANTS)} mutants. `make mutants` exits 0 only when every one is caught."]
    return {"ablation": harness.table_md(rec), "mutants": "\n".join(rows)}


def render(text, blks):
    for name, body in blks.items():
        pat = re.compile(rf"(<!-- regen:{name} -->\n).*?(\n<!-- /regen:{name} -->)", re.S)
        if len(pat.findall(text)) != 1:
            raise SystemExit(f"regen: README needs exactly one regen:{name} block")
        text = pat.sub(lambda m: m.group(1) + body + m.group(2), text)
    return text


def main():
    README.write_text(render(README.read_text(), blocks()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
