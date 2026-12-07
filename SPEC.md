# SPEC

One row per claim. Run the command to check the claim. All claims hold on a synthetic fixture with a deterministic stub solver and no model call.

| # | claim | command |
|---|---|---|
| 1 | `pack` never exceeds the budget, keeps pinned items, and raises `BudgetError` when pinned items cannot fit | `python3 -m pytest -q tests/test_context.py -k pack` |
| 2 | Compression keeps every number, id and negation, or returns the original text | `python3 -m pytest -q tests/test_context.py -k compress` |
| 3 | Untrusted text is fenced as data and cannot close its own fence | `python3 -m pytest -q tests/test_context.py -k fenced` |
| 4 | A cassette miss fails closed with exit 2 | `python3 -m pytest -q tests/test_harness.py -k cassette` |
| 5 | Two runs write a byte-identical receipt | `python3 -m pytest -q tests/test_harness.py -k byte_identical` |
| 6 | The thresholds gate exits 1 on a breach | `python3 -m pytest -q tests/test_harness.py -k gate` |
| 7 | The selftest catches 4 planted defects and passes the clean control | `python3 harness.py --selftest` |
| 8 | The test suite and selftest run offline with no model and no network | `make test` |
| 9 | Each of 12 planted defects in `context.py` or `harness.py` turns the tests RED | `make mutants` |
| 10 | The ablation table and mutant table in the README are generated from code, never hand edited | `make regen` |
| 11 | No file holds a dotted-quad address | `make scrub` |
