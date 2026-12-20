import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "src" / "lab3"))

from age_groups import (  # type: ignore  # noqa: E402  # pylint: disable=wrong-import-position
    AgeGrouper,
    Respondent,
    parse_respondent,
)


class AgeGroupsTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.grouper = AgeGrouper([18, 25, 35, 45, 60, 80, 100])

    def test_labels(self) -> None:
        self.assertEqual(self.grouper.label(0), "0-18")
        self.assertEqual(self.grouper.label(1), "19-25")
        self.assertEqual(self.grouper.label(7), "101+")

    def test_boundaries(self) -> None:
        people = [Respondent("A", 18), Respondent("B", 19), Respondent("C", 101)]
        self.assertEqual(self.grouper.format(people), ["101+: C (101)", "19-25: B (19)", "0-18: A (18)"])

    def test_example(self) -> None:
        lines = [
            "Соколов Андрей Сергеевич,15",
            "Егоров Алан Петрович,7",
            "Ярилова Розалия Трофимовна,29",
            "Старостин Ростислав Ермолаевич,50",
            "Иванов Варлам Якунович,88",
            "Дьячков Нисон Иринеевич,88",
            "Кошельков Захар Брониславович,105",
        ]
        result = self.grouper.format([parse_respondent(x) for x in lines])
        self.assertEqual(
            result,
            [
                "101+: Кошельков Захар Брониславович (105)",
                "81-100: Дьячков Нисон Иринеевич (88), Иванов Варлам Якунович (88)",
                "46-60: Старостин Ростислав Ермолаевич (50)",
                "26-35: Ярилова Розалия Трофимовна (29)",
                "0-18: Соколов Андрей Сергеевич (15), Егоров Алан Петрович (7)",
            ],
        )

    def test_empty(self) -> None:
        self.assertEqual(self.grouper.format([]), [])

    def test_parse(self) -> None:
        self.assertEqual(parse_respondent("Иванов Иван,30"), Respondent("Иванов Иван", 30))
