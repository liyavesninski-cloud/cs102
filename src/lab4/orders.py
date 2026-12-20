"""Обработка заказов продуктового онлайн-магазина."""

import pathlib
import re
from dataclasses import dataclass

BASE_DIR = pathlib.Path(__file__).resolve().parent
RUSSIA = {"Россия", "Российская Федерация"}
PRIORITIES = {"MAX": 0, "MIDDLE": 1, "LOW": 2}
PHONE_RE = re.compile(r"^\+\d-\d{3}-\d{3}-\d{2}-\d{2}$")
NO_DATA = "no data"
ADDRESS_ERROR = 1
PHONE_ERROR = 2


@dataclass(frozen=True)
class Order:
    """Один заказ из файла."""

    number: str
    products: str
    name: str
    address: str
    phone: str
    priority: str


def parse_order(line: str) -> Order | None:
    """Разобрать строку файла; вернуть None, если строка не похожа на заказ."""
    parts = line.rstrip("\r\n").split(";")
    if len(parts) != 6:
        return None
    return Order(*(p.strip() for p in parts))


def split_address(address: str) -> list[str] | None:
    """Разбить адрес на страну, регион, город и улицу; None, если адрес неверный."""
    parts = [p.strip() for p in address.split(". ", 3)]
    if len(parts) != 4 or not all(parts):
        return None
    return parts


def validate(order: Order) -> list[tuple[int, str]]:
    """Вернуть список ошибок заказа в виде (тип ошибки, значение)."""
    errors = []
    if not order.phone:
        errors.append((PHONE_ERROR, NO_DATA))
    elif not PHONE_RE.match(order.phone):
        errors.append((PHONE_ERROR, order.phone))
    if not order.address:
        errors.append((ADDRESS_ERROR, NO_DATA))
    elif split_address(order.address) is None:
        errors.append((ADDRESS_ERROR, order.address))
    return errors


def format_products(products: str) -> str:
    """Свернуть повторы: 'Сыр, Хлеб, Сыр' -> 'Сыр x2, Хлеб'."""
    counts: dict[str, int] = {}
    for item in products.split(", "):
        item = item.strip()
        if item:
            counts[item] = counts.get(item, 0) + 1
    return ", ".join(f"{name} x{count}" if count > 1 else name for name, count in counts.items())


def sort_key(order: Order) -> tuple[int, str, int]:
    """Сначала Россия, потом страны по алфавиту, внутри страны приоритет от MAX до LOW."""
    parts = split_address(order.address)
    assert parts is not None
    country = parts[0]
    priority = PRIORITIES.get(order.priority, len(PRIORITIES))
    if country in RUSSIA:
        return (0, "", priority)
    return (1, country, priority)


def format_order(order: Order) -> str:
    """Строка валидного заказа для выходного файла."""
    parts = split_address(order.address)
    assert parts is not None
    address = ". ".join(parts[1:])
    fields = [
        order.number,
        format_products(order.products),
        order.name,
        address,
        order.phone,
        order.priority,
    ]
    return ";".join(fields)


def process(lines: list[str]) -> tuple[list[str], list[str]]:
    """Вернуть строки для order_country.txt и non_valid_orders.txt."""
    valid: list[Order] = []
    non_valid: list[str] = []
    for line in lines:
        order = parse_order(line)
        if order is None:
            continue
        errors = validate(order)
        for error_type, value in errors:
            non_valid.append(f"{order.number};{error_type};{value}")
        if not errors:
            valid.append(order)
    valid.sort(key=sort_key)
    return [format_order(o) for o in valid], non_valid


def main() -> None:
    """Прочитать orders.txt и записать два результирующих файла."""
    with open(BASE_DIR / "orders.txt", encoding="utf-8") as file:
        lines = file.readlines()
    valid, non_valid = process(lines)
    with open(BASE_DIR / "order_country.txt", "w", encoding="utf-8") as file:
        file.write("\n".join(valid) + "\n")
    with open(BASE_DIR / "non_valid_orders.txt", "w", encoding="utf-8") as file:
        file.write("\n".join(non_valid) + "\n")


if __name__ == "__main__":
    main()
