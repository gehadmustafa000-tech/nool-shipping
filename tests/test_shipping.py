"""Checks from SPEC.md, written before the module."""
import csv
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from shipping import ShippingError, shipping_fee  # noqa: E402


@pytest.mark.parametrize(
    "gov, weight, total, expected",
    [
        ("Giza", "2.01", "300.00", "60.00"),      # check 1
        ("Cairo", "2.0", "300.00", "50.00"),      # check 2
        ("Cairo", "3.01", "300.00", "70.00"),     # check 3
        ("Alexandria", "1.0", "1500.00", "0.00"), # check 4
        ("Aswan", "5.0", "1499.99", "115.00"),    # check 5
        ("  gIZa ", "1.5", "200.00", "50.00"),    # check 6
        ("Red Sea", "2.5", "100.00", "95.00"),    # check 9
        ("Matrouh", "3", "100.00", "95.00"),      # exactly 3 kg adds only 10
        ("Monufia", "0.01", "10", "65.00"),
    ],
)
def test_fee(gov, weight, total, expected):
    fee = shipping_fee(gov, weight, total)
    assert isinstance(fee, Decimal)
    assert fee == Decimal(expected)
    assert str(fee) == expected  # always 2 decimals


@pytest.mark.parametrize(
    "gov, weight, total, code",
    [
        ("Mansoura", "1.0", "300.00", "UNKNOWN_GOVERNORATE"),  # check 7
        ("Mansoura", "1.0", "2000.00", "UNKNOWN_GOVERNORATE"), # error beats free shipping
        ("Cairo", "0", "300.00", "INVALID_WEIGHT"),            # check 8
        ("Cairo", "-1", "300.00", "INVALID_WEIGHT"),
        ("Cairo", "abc", "300.00", "INVALID_NUMBER"),
        ("Cairo", "1", "-5", "INVALID_TOTAL"),
    ],
)
def test_errors(gov, weight, total, code):
    with pytest.raises(ShippingError) as exc:
        shipping_fee(gov, weight, total)
    assert exc.value.code == code


def run_cli(csv_path):
    return subprocess.run(
        [sys.executable, str(ROOT / "shipping.py"), str(csv_path)],
        capture_output=True, text=True, encoding="utf-8",
    )


def test_cli_with_bom_and_arabic(tmp_path):
    path = tmp_path / "orders.csv"
    path.write_text(
        "order_id,customer,governorate,weight_kg,order_total,note\n"
        "A1,أحمد محمود,Giza,2.01,300.00,\n"
        "A2,Omar,Mansoura,1,300,\n",
        encoding="utf-8-sig",  # Excel-style BOM
    )
    result = run_cli(path)
    assert "A1  60.00 EGP" in result.stdout
    assert "A2  ERROR UNKNOWN_GOVERNORATE" in result.stdout
    assert result.returncode == 1  # bad row is reported, not dropped


def test_cli_all_ok_exits_zero(tmp_path):
    path = tmp_path / "orders.csv"
    path.write_text(
        "order_id,customer,governorate,weight_kg,order_total,note\nB1,Laila,Cairo,1,100,\n",
        encoding="utf-8",
    )
    result = run_cli(path)
    assert result.returncode == 0
    assert "B1  50.00 EGP" in result.stdout


def test_cli_missing_file(tmp_path):
    assert run_cli(tmp_path / "nope.csv").returncode == 2


def test_generated_data_has_every_tricky_row():
    subprocess.run([sys.executable, str(ROOT / "make_data.py")], check=True, cwd=ROOT)
    with (ROOT / "orders.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert 20 <= len(rows) <= 50
    pairs = {(r["governorate"], r["weight_kg"], r["order_total"]) for r in rows}
    for expected in [
        ("Cairo", "2.0", "300.00"),
        ("Giza", "2.01", "300.00"),
        ("Alexandria", "1.00", "1500.00"),
        ("  gIZa ", "1.50", "200.00"),
        ("Mansoura", "1.00", "300.00"),
        ("Cairo", "0", "300.00"),
    ]:
        assert expected in pairs, expected
@pytest.mark.parametrize("weight", ["1_0", "1e1", "٣", "NaN", "1,5"])
def test_rejects_non_plain_numbers(weight):
    with pytest.raises(ShippingError) as exc:
        shipping_fee("Cairo", weight, "300")
    assert exc.value.code == "INVALID_NUMBER"