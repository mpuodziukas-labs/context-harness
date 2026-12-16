# Controls

This is a control template, not an operating control. Each row names a NIST control this repo supports and the command that shows it. "Supports" means the repo is evidence toward the control. It does not mean that any system has put the control in place or that the control works there.

<!-- controls:begin sha=5af1a2ad -->
| framework | control | control title | what this repo does | proving command |
|---|---|---|---|---|
| NIST SP 800-53 Rev 5 | SI-10 | Information Input Validation | Tests that untrusted text is fenced as data and cannot close its own fence. | `python3 -m pytest -q tests/test_context.py -k fenced` |
| NIST AI RMF 1.0 | MEASURE 2.7 | AI systems evaluated for trustworthy characteristics | Evaluates a prompt-injection guard that fences untrusted text in packed context. | `python3 -m pytest -q tests/test_context.py -k fenced` |
| NIST AI RMF 1.0 | MEASURE 2.3 | AI systems evaluated for trustworthy characteristics | Tests that the thresholds gate exits 1 when an ablation breaches a pinned limit. | `python3 -m pytest -q tests/test_harness.py -k gate` |
| NIST SP 800-53 Rev 5 | SA-11 | Developer Testing and Evaluation | Plants four defects and requires the gate to catch each while the clean control passes. | `python3 harness.py --selftest` |
<!-- controls:end -->

The OSCAL file [controls/assessment-results.json](controls/assessment-results.json) also holds the 4 SP 800-53 and AI RMF rows. The receipts-to-oscal tool wrote it in OSCAL 1.1.x from one run of each command. It leaves out the CSF 2.0, SSDF and AI 600-1 rows, because the tool reads only SP 800-53 and AI RMF ids. A script writes this page. To change it, edit the row source and rebuild.
