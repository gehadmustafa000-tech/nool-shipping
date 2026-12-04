# SPEC — Nool Shipping Fee Calculator (Module A)

## What it does
Given a governorate, a parcel weight (kg) and an order total (EGP), return the shipping fee in EGP.
A command `python shipping.py orders.csv` reads every order and prints its fee (or an error code).

## Inputs / outputs
- Function: `shipping_fee(governorate: str, weight_kg, order_total) -> Decimal` (fee with 2 decimals).
  `weight_kg` and `order_total` may be `str`, `int` or `Decimal`.
- On bad input it raises `ShippingError` with a `.code`: `UNKNOWN_GOVERNORATE`, `INVALID_WEIGHT`,
  `INVALID_TOTAL`, `INVALID_NUMBER`.
- CSV `orders.csv` (UTF-8, may start with a BOM): `order_id, customer, governorate, weight_kg, order_total, note`.
- Command output, one line per order: `ORD-001  60.00 EGP` or `ORD-005  ERROR UNKNOWN_GOVERNORATE`.
  Exit code 0 if all rows are OK, 1 if any row had an error, 2 if the file is missing / has wrong columns.

## Rules
1. Zone 1, base 50 EGP: Cairo, Giza.
2. Zone 2, base 65 EGP: Alexandria, Qalyubia, Sharqia, Gharbia, Dakahlia, Beheira, Monufia.
3. Zone 3, base 85 EGP: Aswan, Luxor, Qena, Sohag, Assiut, Minya, Red Sea, Matrouh.
4. Names match ignoring upper/lower case and surrounding spaces. Anything else → `UNKNOWN_GOVERNORATE`.
5. Base fee covers up to 2 kg. Each extra kg **or part of a kg** adds 10 EGP (round the extra weight **up**).
6. Free shipping (0.00) when order total is **1,500.00 or more** (`>=`, not `>`).
7. Weight must be > 0, else `INVALID_WEIGHT`. Negative order total → `INVALID_TOTAL`.
8. Errors win over free shipping: an unknown governorate with total 2000 is still an error.
9. All money uses `Decimal`, never `float`; results are quantized to 0.01 with ROUND_HALF_UP.

## Edge cases
- Weight exactly 2.0 → no extra charge. Weight 2.01 → +10.
- Order total exactly 1500.00 → free; 1499.99 → not free.
- `"  gIZa "` → treated as Giza.
- Unknown governorate (`Mansoura`), weight 0, weight `abc`.

## Checks (input → expected output)
| # | Governorate | Weight | Total | Expected |
|---|---|---|---|---|
| 1 | Giza | 2.01 | 300.00 | 60.00 |
| 2 | Cairo | 2.0 | 300.00 | 50.00 |
| 3 | Cairo | 3.01 | 300.00 | 70.00 |
| 4 | Alexandria | 1.0 | 1500.00 | 0.00 |
| 5 | Aswan | 5.0 | 1499.99 | 115.00 |
| 6 | `"  gIZa "` | 1.5 | 200.00 | 50.00 |
| 7 | Mansoura | 1.0 | 300.00 | UNKNOWN_GOVERNORATE |
| 8 | Cairo | 0 | 300.00 | INVALID_WEIGHT |
| 9 | Red Sea | 2.5 | 100.00 | 95.00 |
