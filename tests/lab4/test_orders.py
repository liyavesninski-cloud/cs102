"""Тесты обработки заказов."""
# pylint: disable=line-too-long

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "src" / "lab4"))

from orders import Order, format_products, parse_order, process, split_address, validate  # type: ignore  # noqa: E402  # pylint: disable=wrong-import-position,import-error

GOOD_ADDRESS = "Россия. Москва. Москва. Тверская"
GOOD_PHONE = "+7-912-345-67-89"


def make_order(address: str = GOOD_ADDRESS, phone: str = GOOD_PHONE) -> Order:
    return Order("12345", "Сыр", "Иванов Иван", address, phone, "MAX")


class OrdersTestCase(unittest.TestCase):
    def test_format_products(self) -> None:
        self.assertEqual(
            format_products("Сыр, Колбаса, Сыр, Макароны, Колбаса"),
            "Сыр x2, Колбаса x2, Макароны",
        )
        self.assertEqual(format_products("Хлеб"), "Хлеб")

    def test_split_address(self) -> None:
        self.assertEqual(split_address(GOOD_ADDRESS), ["Россия", "Москва", "Москва", "Тверская"])
        self.assertIsNone(split_address("Япония. Шибуя. Шибуя-кроссинг"))
        self.assertIsNone(split_address(""))

    def test_valid_order(self) -> None:
        self.assertEqual(validate(make_order()), [])

    def test_bad_phone(self) -> None:
        self.assertEqual(validate(make_order(phone="+4-989-234-56")), [(2, "+4-989-234-56")])

    def test_empty_phone(self) -> None:
        self.assertEqual(validate(make_order(phone="")), [(2, "no data")])

    def test_empty_address(self) -> None:
        self.assertEqual(validate(make_order(address="")), [(1, "no data")])

    def test_two_errors(self) -> None:
        errors = validate(make_order(address="Япония. Шибуя", phone="123"))
        self.assertEqual(errors, [(2, "123"), (1, "Япония. Шибуя")])

    def test_parse_order(self) -> None:
        self.assertIsNone(parse_order("не заказ"))
        order = parse_order("1;Сыр;Иванов Иван;;+7-912-345-67-89;LOW\n")
        assert order is not None
        self.assertEqual(order.address, "")
        self.assertEqual(order.priority, "LOW")

    def test_process(self) -> None:
        lines = [
            "31987;Сыр, Колбаса, Сыр;Петрова Анна;Россия. Ленинградская область. Санкт-Петербург. Фонтанка;+7-921-456-78-90;MIDDLE",
            "87459;Молоко, Хлеб, Молоко;Иванов Иван Иванович;Россия. Московская область. Москва. Пушкина;+7-912-345-67-89;MAX",
            "48276;Яблоки, Яблоки;Алексеев Алексей;Италия. Лацио. Рим. Колизей;+3-061-234-56-78;MAX",
            "72901;Чай;Михайлов Сергей;Великобритания. Англия. Лондон. Бейкер-стрит;+4-207-946-09-58;LOW",
            "56342;Хлеб;Смирнова Мария;Германия. Бавария. Мюнхен. Мариенплац;+4-989-234-56;LOW",
            "90385;Сыр;Николаев Николай;;+1-416-123-45-67;LOW",
            "84756;Сыр;Васильева Анна;Япония. Шибуя. Шибуя-кроссинг;+8-131-234-5678;MAX",
        ]
        valid, non_valid = process(lines)
        self.assertEqual(
            valid,
            [
                "87459;Молоко x2, Хлеб;Иванов Иван Иванович;Московская область. Москва. Пушкина;+7-912-345-67-89;MAX",
                "31987;Сыр x2, Колбаса;Петрова Анна;Ленинградская область. Санкт-Петербург. Фонтанка;+7-921-456-78-90;MIDDLE",
                "72901;Чай;Михайлов Сергей;Англия. Лондон. Бейкер-стрит;+4-207-946-09-58;LOW",
                "48276;Яблоки x2;Алексеев Алексей;Лацио. Рим. Колизей;+3-061-234-56-78;MAX",
            ],
        )
        self.assertEqual(
            non_valid,
            [
                "56342;2;+4-989-234-56",
                "90385;1;no data",
                "84756;2;+8-131-234-5678",
                "84756;1;Япония. Шибуя. Шибуя-кроссинг",
            ],
        )