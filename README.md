# Nool — Shipping Fee Calculator

Week 4 task: a small module built with GitHub Copilot, then critiqued (see `CRITIQUE.md`).
Python 3.11+, standard library only (pytest for tests).

## Generate the data
```bash
python make_data.py          # writes orders.csv (30 synthetic rows, seed 42, UTF-8)
```

## Run the module
```bash
python shipping.py orders.csv
```
Prints `ORDER_ID  FEE EGP` per order, or `ORDER_ID  ERROR CODE`. Exit code 1 if any row had an error.

## Run the tests
```bash
pip install pytest
python -m pytest -q
```

## Files
| File | What it holds |
|---|---|
| `SPEC.md` | Spec, written before the code |
| `.github/copilot-instructions.md` | Copilot rules file |
| `make_data.py` / `orders.csv` | Data generator and generated data |
| `shipping.py` | The module |
| `tests/` | Checks from the spec |
| `PROMPTS.md` | Every Copilot prompt, mode, model, outcome |
| `CRITIQUE.md` | Review of the generated code |
