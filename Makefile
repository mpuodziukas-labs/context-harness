PY ?= python3
.PHONY: verify test mutants regen scrub
verify:
	bash scripts/verify.sh
test: scrub
	$(PY) -m pytest -q
	$(PY) harness.py --selftest
mutants:
	$(PY) mutants.py
regen:
	$(PY) regen.py
scrub:
	$(PY) scrub.py

.PHONY: selftest
selftest: mutants  ## planted-bug run: every planted bug must be caught
