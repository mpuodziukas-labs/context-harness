# context-harness

[![CI](https://github.com/mpuodziukas-labs/context-harness/actions/workflows/ci.yml/badge.svg)](https://github.com/mpuodziukas-labs/context-harness/actions/workflows/ci.yml)

Quickstart: `bash scripts/verify.sh` prints `GREEN` (details: [Verify in 60s](#verify-in-60s)).

Proves: context engineering (budget packing, edge ordering, fidelity-checked compression, dedupe, trust fencing) and harness engineering (task/solver/scorer split, cassette replay, ablation, thresholds gate, mutation-style selftest) work end to end with no model call and no network.

Python 3 standard library only. `pytest` is the single test dependency.

## Honesty Statement

All tasks are synthetic and the solver is a deterministic stub that answers only from the packed context; no model is called. The ablation shows what each technique does on this fixture. It does not show how a real model would respond to the same contexts. See Limitations.

## What is inside

- `context.py`: `pack` (priority order, never over budget, pinned items kept or `BudgetError`), `order` (best items at both edges), `compress` (extractive; every number, id and negation must survive or the original text is returned), `dedupe` / `drop_stale` (sha256 and timestamp), `render` (untrusted segments are fenced as data, markers escaped, never merged into instructions).
- `harness.py`: tasks, a stub solver that answers only from the packed context, a cassette keyed by `sha256(prompt + params)` (a missing entry fails closed, exit 2), the ablation table, a receipt, and the thresholds gate (exit 1 on breach).
- `thresholds.json`: floors set below the measured run.
- `scripts/verify.sh`: pytest, selftest, gate, byte-identical receipt check, shellcheck.

## Ablation (synthetic)

Synthetic tasks, a deterministic stub solver, and a synthetic U-shaped position weight in that solver. These numbers measure the context techniques against this fixture only. They say nothing about any real model.

`full` uses all five techniques, `none` uses none (head truncation to the budget), `-x` removes one technique, `+x` uses only that technique. Accuracy is exact answer match. Fact survival means the target record still carries its number, id and negation inside the final context.

| config | accuracy | fact survival | mean tokens |
|---|---|---|---|
| full | 24/24 (1.0) | 24/24 (1.0) | 117.0 |
| none | 0/24 (0.0) | 0/24 (0.0) | 130.0 |
| -pack | 24/24 (1.0) | 24/24 (1.0) | 117.0 |
| -order | 0/24 (0.0) | 24/24 (1.0) | 117.0 |
| -compress | 0/24 (0.0) | 0/24 (0.0) | 124.0 |
| -dedupe | 24/24 (1.0) | 24/24 (1.0) | 130.0 |
| -fence | 0/24 (0.0) | 24/24 (1.0) | 103.0 |
| +pack | 0/24 (0.0) | 0/24 (0.0) | 124.0 |
| +order | 0/24 (0.0) | 24/24 (1.0) | 130.0 |
| +compress | 24/24 (1.0) | 24/24 (1.0) | 130.0 |
| +dedupe | 24/24 (1.0) | 0/24 (0.0) | 130.0 |
| +fence | 0/24 (0.0) | 0/24 (0.0) | 130.0 |

Read it honestly: in this fixture `-pack` and `-dedupe` cost nothing because compression already frees enough room, so those techniques are redundant here, not proven useless. On the first task, `-fence` fails because the injected untrusted segment wins, and `-order` fails because a distractor at an edge outscores the target left mid-context.

## Limitations

- The tasks are synthetic and the solver is a deterministic stub, so the results measure the techniques against this fixture only. They say nothing about any real model.
- The stub solver carries a synthetic U-shaped position weight. The `-order` result depends on that weight and on a distractor placed at an edge, so it is a property of the fixture.
- `-pack` and `-dedupe` cost nothing here because compression already frees enough room. That makes them redundant in this fixture, not proven useless.
- Fact survival checks only that the target record keeps its number, id and negation. It is not a measure of meaning preserved.
- The floors in `thresholds.json` are set below the measured run. They are regression guards, not targets.

## Selftest

`python3 harness.py --selftest` plants four defects and one clean control. Each defect must turn its check RED, the control must stay GREEN:

- budget overflow
- pinned item dropped
- compression loses a number
- cassette miss passes silently

## Verify in 60s

```
python3 -m pip install pytest
bash scripts/verify.sh
```

Expected tail: `receipt byte-identical: OK` and `VERIFY GREEN`. To refresh the cassette after changing the stub solver or the fixture: `python3 harness.py record`, then review the diff.

## License

MIT
