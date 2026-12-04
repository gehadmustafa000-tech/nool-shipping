# PROMPTS

| # | Prompt (as typed) | Mode | Model | Outcome |
|---|---|---|---|---|
| 1 | Read SPEC.md and plan shipping.py in 3 small steps. Don't write code yet. | Ask | Copilot Fusion | rejected: "Sorry, something went wrong" (account/session error) |
| 2 | hi | Ask | Auto | rejected: same error; fixed by signing out and in again, updating VS Code |
| 3 | Read #SPEC.md and plan shipping.py in 3 small steps. Don't write code yet. | Ask | Auto | accepted: 3-step plan, no code |
| 4 | ZONE_FEES = { | inline | Auto | accepted for the record, wrong: invented zone1/2/3 keys and fees 5.00/7.50/10.00 |
| 5 | def base_fee(governorate: str) -> Decimal: | inline | Auto | accepted for the record, wrong: looks up the governorate in zone keys, no strip/casefold, raises ValueError |
| 6 | Implement shipping_fee() and main() in shipping.py following #SPEC.md and the tests in #tests/test_shipping.py. Don't change SPEC.md or the tests. | Agent | Auto | accepted then reviewed: 18/19 tests passed, rewrote my inline base_fee and ZONE_FEES |
| 7 | (no Copilot prompt) number-validation fix written by hand | - | - | - |