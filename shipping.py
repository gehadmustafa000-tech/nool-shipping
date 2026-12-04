import csv
import sys
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_HALF_UP
from pathlib import Path


class ShippingError(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


ZONE_FEES = {
    "zone1": Decimal("50"),
    "zone2": Decimal("65"),
    "zone3": Decimal("85"),
}

GOVERNORATE_ZONES = {
    "cairo": "zone1",
    "giza": "zone1",
    "alexandria": "zone2",
    "qalyubia": "zone2",
    "sharqia": "zone2",
    "gharbia": "zone2",
    "dakahlia": "zone2",
    "beheira": "zone2",
    "monufia": "zone2",
    "aswan": "zone3",
    "luxor": "zone3",
    "qena": "zone3",
    "sohag": "zone3",
    "assiut": "zone3",
    "minya": "zone3",
    "red sea": "zone3",
    "matrouh": "zone3",
}

CENT = Decimal("0.01")
REQUIRED_COLUMNS = [
    "order_id",
    "customer",
    "governorate",
    "weight_kg",
    "order_total",
    "note",
]


def _decimal_value(value, code):
    try:
        number = Decimal(str(value).strip())
    except (InvalidOperation, TypeError, ValueError):
        raise ShippingError("INVALID_NUMBER")
    if not number.is_finite():
        raise ShippingError("INVALID_NUMBER")
    return number


def base_fee(governorate: str) -> Decimal:
    name = str(governorate).strip().casefold()
    zone = GOVERNORATE_ZONES.get(name)
    if zone is None:
        raise ShippingError("UNKNOWN_GOVERNORATE")
    return ZONE_FEES[zone]


def shipping_fee(governorate: str, weight_kg, order_total) -> Decimal:
    base = base_fee(governorate)
    weight = _decimal_value(weight_kg, "INVALID_NUMBER")
    if weight <= 0:
        raise ShippingError("INVALID_WEIGHT")

    total = _decimal_value(order_total, "INVALID_NUMBER")
    if total < 0:
        raise ShippingError("INVALID_TOTAL")

    if total >= Decimal("1500"):
        return Decimal("0.00")

    extra_weight = (weight - Decimal("2")).copy_abs()
    if weight > Decimal("2"):
        extra_units = extra_weight.to_integral_value(rounding=ROUND_CEILING)
    else:
        extra_units = Decimal("0")

    fee = base + extra_units * Decimal("10")
    return fee.quantize(CENT, rounding=ROUND_HALF_UP)


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("ERROR expected one CSV file", file=sys.stderr)
        return 2

    path = Path(args[0])
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            if reader.fieldnames != REQUIRED_COLUMNS:
                print("ERROR wrong CSV columns", file=sys.stderr)
                return 2

            had_error = False
            for row in reader:
                order_id = row.get("order_id") or ""
                try:
                    fee = shipping_fee(
                        row.get("governorate"),
                        row.get("weight_kg"),
                        row.get("order_total"),
                    )
                    print(f"{order_id}  {fee:.2f} EGP")
                except ShippingError as error:
                    had_error = True
                    print(f"{order_id}  ERROR {error.code}")
            return 1 if had_error else 0
    except FileNotFoundError:
        print("ERROR file not found", file=sys.stderr)
        return 2
    except (OSError, csv.Error):
        print("ERROR unable to read CSV", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
