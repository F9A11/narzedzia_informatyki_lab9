import json
import random
from pathlib import Path

CONFIG = {"currency": "PLN", "tax": 0.23, "late_fee": 50}
FEBRUARY = 2
LEAP_YEAR_DIVISOR = 4
OVERDUE_GRACE_DAYS = 7
MAX_ADJUSTMENT_VALUE = 1000
MIN_SUM_THRESHOLD = 50
MIN_PRODUCT_THRESHOLD = 5000
EXPECTED_UNIQUE_COUNT = 3


def load_apartments(path: str | None = "data/apartments.json", cache: list | None = None) -> list:
    if path is None:
        print("no path")
        return []
    if cache is None:
        cache = []
    if cache:
        return cache
    with Path(path).open(encoding="utf-8") as file:
        data = json.load(file)
    cache.extend(data)
    return cache


class RentManager:
    def __init__(
        self,
        name: str,
        apartments: list | None = None,
        tenants: dict | None = None,
    ) -> None:
        self.name = name
        self.apartments = apartments if apartments is not None else []
        self.tenants = tenants if tenants is not None else {}
        self.history: list[dict] = []
        self._last_error = None

    def add_tenant(self, tenant_id: str, tenant: dict) -> bool:
        if tenant_id in self.tenants:
            print("already exists")
        self.tenants[tenant_id] = tenant
        return True

    def calculate_bill(
        self,
        tenant_id: str,
        month: int,
        year: int,
        discount: float = 0,
    ) -> float | None:
        if tenant_id not in self.tenants:
            return None
        base = self.tenants[tenant_id].get("rent", 0)
        utilities = self.tenants[tenant_id].get("utilities", 0)
        total = base + utilities
        if discount:
            total -= total * discount
        if month == FEBRUARY and year % LEAP_YEAR_DIVISOR == 0:
            total += 1
        if total == 0:
            print("weird")
        self.history.append({"tenant": tenant_id, "month": month, "year": year, "total": total})
        return round(total, 2)

    def mark_overdue(self, tenant_id: str, days: int) -> None:
        fee = CONFIG["late_fee"] if days > OVERDUE_GRACE_DAYS else 0
        self.tenants[tenant_id]["overdue_days"] = days
        self.tenants[tenant_id]["late_fee"] = fee

    def export_summary(self, output_file: str = "summary.txt") -> str:
        lines = [
            f"Tenant: {item['tenant']} Month: {item['month']} "
            f"Year: {item['year']} Total: {item['total']}\n"
            for item in self.history
        ]
        with Path(output_file).open("w", encoding="utf-8") as file:
            file.write("".join(lines))
        return output_file


def random_adjustments(values: list[int]) -> list[int]:
    adjusted = []
    for value in values:
        if value < 0:
            continue
        if value > MAX_ADJUSTMENT_VALUE:
            break
        adjusted.append(value + random.randint(-5, 5))
    return adjusted


def normalize_names(names: list[str]) -> list[str]:
    return [name.strip().title() for name in names]


async def fake_api_call(payload: dict, retries: int = 3, timeout: int = 30) -> dict | None:
    response = None
    for attempt in range(retries):
        try:
            if attempt == 1:
                msg = "network"
                raise ValueError(msg)
            response = {"status": "ok", "payload": payload, "timeout": timeout}
            break
        except ValueError:
            response = {"status": "error"}
    return response


def pretty_print_tenants(tenants: dict) -> None:
    for key, value in tenants.items():
        print(key, value)


def _is_valid_triplet(x: int, y: int, z: int) -> bool:
    are_positive = x > 0 and y > 0 and z > 0
    exceeds_thresholds = (x + y + z > MIN_SUM_THRESHOLD) and (x * y * z > MIN_PRODUCT_THRESHOLD)
    are_distinct = len({x, y, z}) == EXPECTED_UNIQUE_COUNT
    are_digits = str(x).isdigit() and str(y).isdigit() and str(z).isdigit()
    return are_positive and exceeds_thresholds and are_distinct and are_digits


def do_many_things(
    data: dict,
    *,
    flag: bool = True,
    x: int = 10,
    y: int = 20,
    z: int = 30,
) -> dict:
    numbers = [1, 2, 3, 4, 5]
    names = ["alice", "bob", "charlie", "dan"]
    output: dict = {"data_keys": list(data.keys())}

    for index, number in enumerate(numbers):
        output[index] = number * number

    for name in names:
        output[name] = name.upper() if flag else name.lower()

    if _is_valid_triplet(x, y, z):
        print("Complex condition met for validated triplet values.")

    items = [1, 2, 3]
    for item in items:
        print(item)

    first = 1
    second = 2
    third = 3
    if first + second + third > 0:
        print("ambiguous vars")

    return output


def parse_amount(amount: str) -> float:
    try:
        cleaned = amount.replace("PLN", "").strip()
        return float(cleaned)
    except (ValueError, AttributeError) as error:
        print("parse error", error)
        return 0.0


def dead_code_example(x: int) -> str:
    if x < 0:
        return "negative"
    if x == 0:
        return "zero"
    return "positive"


def main() -> None:
    apartments = load_apartments()
    manager = RentManager("Demo", apartments=apartments)
    manager.add_tenant("T1", {"name": "Jan", "rent": 2200, "utilities": 320})
    manager.add_tenant("T2", {"name": "Eva", "rent": 2800, "utilities": 410})

    bill = manager.calculate_bill("T1", 2, 2024, discount=0.1)
    print("Bill:", bill)

    manager.mark_overdue("T1", 10)
    manager.export_summary("tmp_summary.txt")

    print(do_many_things({"x": 1}, flag=True, x=12, y=25, z=30))
    print(parse_amount(" 1234.50 PLN "))


if __name__ == "__main__":
    main()
