# CRITIQUE: Copilot's shipping.py

Commits: inline version `881e258`, Agent version `4a00d90`, my fix `<FIX>`.

## 1. What Copilot got right
| # | What it did well | Evidence |
|---|---|---|
| 1 | The Agent handled every tricky row in orders.csv | `python shipping.py orders.csv`: ORD-003 (2.0 kg) 50.00, ORD-006 (2.01 kg) 60.00, ORD-014 ("  gIZa ") 50.00, ORD-027 (total 1500.00) 0.00, ORD-005 (weight 0) INVALID_WEIGHT, ORD-017 (Mansoura) UNKNOWN_GOVERNORATE; exit code 1 |
| 2 | The Agent followed the rules: tests and SPEC.md untouched | `git status` after the Agent run showed no change in tests/ or SPEC.md; `pytest` gave 18 passed on the Agent's code (the 19th failed only because Windows had orders.csv locked) |
| 3 | Money uses Decimal with ROUND_CEILING for extra weight and `>=` for free shipping | Checks 1-5 and 9 in SPEC.md pass (e.g. Giza 2.01 kg, 300.00 gives 60.00) |

## 2. What Copilot got wrong
### Problem 1: invented fee table (inline)
| Field | |
|---|---|
| Problem | The inline suggestion ignored SPEC.md and invented zone names and fees |
| Code | `ZONE_FEES = {'zone1': Decimal('5.00'), 'zone2': Decimal('7.50'), 'zone3': Decimal('10.00')}` (commit 881e258) |
| Input that showed it | Giza (should be 50 EGP) |
| Expected vs got | 50.00 expected; the table has no governorate keys and the amounts are 5.00/7.50/10.00 |
| How I found it | Read the suggestion against SPEC.md before accepting it |
| Why it matters | Every customer would be charged the wrong shipping fee |

### Problem 2: base_fee looks right but gives a wrong result (inline)
| Field | |
|---|---|
| Problem | Clean code with type hints and a docstring, but it fails for every real governorate |
| Code | `if governorate in ZONE_FEES: return ZONE_FEES[governorate] else: raise ValueError(...)` (commit 881e258) |
| Input that showed it | "Giza" and "  gIZa " |
| Expected vs got | 50.00 expected; got ValueError, because it looks in the keys zone1/zone2/zone3 and does no strip/casefold; it also raises ValueError instead of ShippingError("UNKNOWN_GOVERNORATE") |
| How I found it | Read the function against SPEC.md rules 1-4 before accepting it |
| Why it matters | The docstring promises something the function does not do, so a quick glance would pass it |

### Problem 3: Decimal silently accepts odd number formats (Agent)
| Field | |
|---|---|
| Problem | `Decimal(str(value))` was treated as the validator, so formats the SPEC never defined are accepted |
| Code | `_decimal_value` in `shipping.py` (commit 4a00d90) |
| Input that showed it | weight "1_0" and "1e1" |
| Expected vs got | INVALID_NUMBER expected; got 130.00 (treated as 10 kg) |
| How I found it | Ran my own probe script with extra inputs, beyond the tests |
| Why it matters | A typo like "1_0" in a Nool order would be priced silently instead of being reported |

Minor issues I also noticed: the parameter `code` of `_decimal_value` was never used; `(weight - 2).copy_abs()` is confusing; 1500, 2 and 10 are hard-coded; the CSV column check is strict (exact columns in exact order).

## 3. What I had to change
| # | Change | Why (problem no.) | How I checked it | Commit |
|---|---|---|---|---|
| 1 | Replaced ZONE_FEES/base_fee with GOVERNORATE_ZONES + strip/casefold + ShippingError. Done by the Agent, not by me | 1, 2 | pytest 18 passed; CLI output on orders.csv | 4a00d90 |
| 2 | `_decimal_value` now accepts only plain ASCII numbers (`-?\d+(\.\d+)?`), otherwise INVALID_NUMBER | 3 | new test `test_rejects_non_plain_numbers`; full run 24 passed | <FIX> |
| 3 | Removed the unused `code` parameter | minor issue | full test run green | <FIX> |

## Changes to SPEC.md or tests after building started
SPEC.md: not changed. Tests: I added `test_rejects_non_plain_numbers`; no existing test was changed. Decision: Arabic-Indic digits are rejected too, to keep input strict. The one earlier failure (`test_generated_data_has_every_tricky_row`) was a Windows PermissionError because orders.csv was locked by another program; it is not a Copilot error.

## 4. Reflection
(اكتبها بكلامك إنت، دي مسودة تعدّلها:)
I would trust Copilot's Agent mode when it has SPEC.md and the tests to read, since it got the rules and boundaries right. I would not trust inline suggestions for business rules: they only see the open file and invented the fee table. Clean-looking code with a docstring can still be wrong, so I run the tests first. The line I would add to the rules file: "Validate input strings with an explicit pattern; never rely on Decimal(str(x)) to reject bad input."