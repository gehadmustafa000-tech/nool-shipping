"""Generate orders.csv: synthetic Nool orders with every tricky row included on purpose."""
import csv
import random
from pathlib import Path

SEED = 42
OUT = Path(__file__).with_name("orders.csv")
FIELDS = ["order_id", "customer", "governorate", "weight_kg", "order_total", "note"]

GOVERNORATES = [
    "Cairo", "Giza", "Alexandria", "Qalyubia", "Sharqia", "Gharbia", "Dakahlia", "Beheira",
    "Monufia", "Aswan", "Luxor", "Qena", "Sohag", "Assiut", "Minya", "Red Sea", "Matrouh",
]
CUSTOMERS = [
    "أحمد محمود", "منى عبد الله", "يوسف حسن", "سارة إبراهيم", "كريم مصطفى", "نور الهدى",
    "Omar Khaled", "Laila Samir", "Hassan Fathy", "Mariam Adel", "Tarek Nabil", "Dina Wael",
]

# Tricky rows: fixed, never random.
TRICKY = [
    ("Cairo", "2.0", "300.00", "weight exactly 2.0"),
    ("Giza", "2.01", "300.00", "weight 2.01"),
    ("Alexandria", "1.00", "1500.00", "total exactly 1500.00"),
    ("  gIZa ", "1.50", "200.00", "giza with odd spacing and case"),
    ("Mansoura", "1.00", "300.00", "unknown governorate"),
    ("Cairo", "0", "300.00", "weight 0"),
    ("Aswan", "5.00", "1499.99", "just below free shipping"),
    ("Red Sea", "3.01", "450.00", "3.01 kg adds 20"),
]


def main() -> None:
    rng = random.Random(SEED)
    rows = []
    for gov, weight, total, note in TRICKY:
        rows.append([gov, weight, total, note])
    for _ in range(22):
        rows.append([
            rng.choice(GOVERNORATES),
            f"{rng.uniform(0.3, 9.5):.2f}",
            f"{rng.uniform(80, 2500):.2f}",
            "",
        ])
    rng.shuffle(rows)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(FIELDS)
        for i, (gov, weight, total, note) in enumerate(rows, start=1):
            writer.writerow([f"ORD-{i:03d}", rng.choice(CUSTOMERS), gov, weight, total, note])
    print(f"Wrote {len(rows)} rows to {OUT.name}")


if __name__ == "__main__":
    main()
