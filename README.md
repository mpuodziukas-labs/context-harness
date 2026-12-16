# context-harness

Shows: context engineering (budget packing, edge ordering, fidelity-checked compression, dedupe, trust fencing) and harness engineering (task/solver/scorer split, cassette replay, ablation, thresholds gate, mutation-style selftest). Both work end to end with no model call and no network.

<!-- if-then:begin sha=8e5e3187 -->
Fails when a context-packing ablation drops below a pinned accuracy or token threshold.

| if | then | expect |
|---|---|---|
| you want to see a planted threshold (minimum accuracy raised to 1.1) turn the gate RED | run `bash scripts/planted-demo.sh` | exit 1, last lines below |

```text
| +order | 0/24 (0.0) | 24/24 (1.0) | 130.0 |
| +compress | 24/24 (1.0) | 24/24 (1.0) | 130.0 |
| +dedupe | 24/24 (1.0) | 0/24 (0.0) | 130.0 |
| +fence | 0/24 (0.0) | 0/24 (0.0) | 130.0 |
GATE RED: full accuracy 1.0 < 1.1
```

| caught | limit |
|---|---|
| GATE RED: full accuracy 1.0 < 1.1; full config scored 24/24 (1.0) accuracy | Tasks are synthetic and the solver is a deterministic stub, so results say nothing about any real model. |

Exit 1 here is the gate holding this repo's own planted cases. It does not grade any other result.
<!-- if-then:end -->

[![CI](https://github.com/mpuodziukas-labs/context-harness/actions/workflows/ci.yml/badge.svg)](https://github.com/mpuodziukas-labs/context-harness/actions/workflows/ci.yml)

Result: `make test` prints `selftest 5/5`.

Quickstart: `make test` (details: [Run it in 60s](#verify-in-60s)).

Python 3 standard library only. `pytest` is the single test dependency, pinned in `requirements-dev.txt`.

## The problem

A long-context LLM call fails quietly. The budget overflows and the tail is cut. A pinned instruction is dropped. A compressor deletes the one number that mattered. A web snippet is read as an instruction. None of these raise an error. This repo makes each one a checked, testable property, and measures what each technique buys on a fixed fixture before any model is involved.

## Quickstart

```sh
make test
```

## Honesty Statement

All tasks are synthetic and the solver is a deterministic stub that answers only from the packed context; no model is called. The ablation shows what each technique does on this fixture. It does not show how a real model would respond to the same contexts. See Limitations.

## What is inside

- `context.py` holds five functions. `pack` (priority order, never over budget, pinned items kept or `BudgetError`). `order` (best items at both edges). `compress` (extractive; every number, id and negation must survive or the original text is returned). `dedupe` / `drop_stale` (sha256 and timestamp). `render` (untrusted segments are fenced as data, markers escaped, never merged into instructions).
- `harness.py` holds the tasks and a stub solver that answers only from the packed context. It also holds a cassette keyed by `sha256(prompt + params)` (a missing entry fails closed, exit 2). It holds the ablation table and a receipt. It holds the thresholds gate (exit 1 on breach).
- `thresholds.json`: floors set below the measured run.
- `scripts/verify.sh`: pytest, selftest, gate, byte-identical receipt check, shellcheck.
- `Makefile`, `mutants.py`, `regen.py`, `scrub.py`, `SPEC.md`: the test, mutation, README regeneration, address-scrub and claim-to-command entry points.

## Ablation (synthetic)

Synthetic tasks, a deterministic stub solver, and a synthetic U-shaped position weight in that solver. These numbers measure the context techniques against this fixture only. They say nothing about any real model.

`full` uses all five techniques, `none` uses none (head truncation to the budget), `-x` removes one technique, `+x` uses only that technique. Accuracy is exact answer match. Fact survival means the target record still carries its number, id and negation inside the final context.

<!-- regen:ablation -->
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
<!-- /regen:ablation -->

Read it honestly: in this fixture `-pack` and `-dedupe` cost nothing because compression already frees enough room. Those techniques are redundant here, not proven useless. On the first task, `-fence` fails because the injected untrusted segment wins. `-order` fails because a distractor at an edge outscores the target left mid-context.

## Limitations

- The tasks are synthetic and the solver is a deterministic stub, so the results measure the techniques against this fixture only. They say nothing about any real model.
- The stub solver carries a synthetic U-shaped position weight. The `-order` result depends on that weight and on a distractor placed at an edge, so it is a property of the fixture.
- `-pack` and `-dedupe` cost nothing here because compression already frees enough room. That makes them redundant in this fixture, not proven useless.
- Fact survival checks only that the target record keeps its number, id and negation. It is not a measure of meaning preserved.
- The floors in `thresholds.json` are set below the measured run. They are regression guards, not targets.

## Design decisions and trade-offs

- Fail closed over best effort. `pack` raises `BudgetError` when pinned items cannot fit, and a cassette miss exits 2. The cost is a hard stop where a lenient system would carry on with a degraded prompt.
- Compression is extractive and gated. A sentence carrying a number, id or negation is never dropped, and if the result loses any protected fact the original text is returned. The cost is a lower compression ratio than an abstractive summarizer would reach, and the fact check is a regex heuristic, not a meaning check.
- Token count is whitespace split. It is deterministic and dependency free, and it is not a real tokenizer, so budgets here are not comparable to a model's token count.
- Replay over live calls. Answers come from a cassette keyed by `sha256(prompt + params)`, so a run is byte-identical and needs no network or model. The cost is that the cassette must be re-recorded when the stub or fixture changes.
- Ablation by removal and by isolation (`-x` and `+x`) so redundancy shows up instead of being averaged away.

## Latency and throughput

Not measured and not claimed. The solver is a stub with no model behind it, so any latency or tokens-per-second figure would describe Python string handling, not serving. The only size figure is mean packed tokens per config, in the table above, counted by whitespace split. There is no SLO or error budget here: the gate in `thresholds.json` is a regression floor on a fixed fixture.

## Reproduce

```
make test       # scrub, pytest, selftest (offline, no model)
make mutants    # plants 12 defects in a scratch copy, each must turn the tests RED
make regen      # rebuilds the generated README blocks from code
```

`SPEC.md` lists each claim with the command that shows it.

## Selftest

`python3 harness.py --selftest` plants four defects and one clean control. Each defect must turn its check RED, the control must stay GREEN:

- budget overflow
- pinned item dropped
- compression loses a number
- cassette miss passes silently

## Run it in 60s

```
python3 -m pip install --require-hashes -r requirements-dev.txt
make test
bash scripts/verify.sh   # adds the gate run, byte-identical receipt and shellcheck
```

Expected tail: `receipt byte-identical: OK` and `VERIFY GREEN`. To refresh the cassette after changing the stub solver or the fixture: `python3 harness.py record`, then review the diff.

## Mutation check

<!-- regen:mutants -->
| mutant | file |
|---|---|
| pack: ignores the budget | `context.py` |
| pack: pinned overflow no longer raises | `context.py` |
| order: best items not at both edges | `context.py` |
| compress: sentences with facts are dropped | `context.py` |
| compress: negation not protected | `context.py` |
| dedupe: keeps the older copy | `context.py` |
| drop_stale: drops pinned items | `context.py` |
| fence: untrusted text not wrapped | `context.py` |
| fence: closing marker not escaped | `context.py` |
| cassette: a miss returns an empty answer | `harness.py` |
| gate: accuracy floor inverted | `harness.py` |
| gate: token ceiling ignored | `harness.py` |

12 mutants. `make mutants` exits 0 only when every one is caught.
<!-- /regen:mutants -->

## License

MIT
