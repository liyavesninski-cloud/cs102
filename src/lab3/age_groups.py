"""Разбивка респондентов опроса по возрастным группам."""

import bisect
import sys
from dataclasses import dataclass
from typing import Dict, Iterable, List


@dataclass(frozen=True)
class Respondent:
    """Участник опроса."""

    name: str
    age: int


class AgeGrouper:
    """Распределяет респондентов по возрастным группам."""

    def __init__(self, bounds: List[int]) -> None:
        self.bounds = sorted(bounds)

    def label(self, index: int) -> str:
        """Название группы по её номеру."""
        if index == len(self.bounds):
            return f"{self.bounds[-1] + 1}+"
        low = 0 if index == 0 else self.bounds[index - 1] + 1
        return f"{low}-{self.bounds[index]}"

    def group(self, respondents: Iterable[Respondent]) -> Dict[int, List[Respondent]]:
        """Сгруппировать респондентов по номеру группы."""
        groups: Dict[int, List[Respondent]] = {}
        for person in respondents:
            index = bisect.bisect_left(self.bounds, person.age)
            groups.setdefault(index, []).append(person)
        return groups

    def format(self, respondents: Iterable[Respondent]) -> List[str]:
        """Получить строки вывода: от старшей группы к младшей."""
        groups = self.group(respondents)
        lines = []
        for index in sorted(groups, reverse=True):
            people = sorted(groups[index], key=lambda p: (-p.age, p.name))
            items = ", ".join(f"{p.name} ({p.age})" for p in people)
            lines.append(f"{self.label(index)}: {items}")
        return lines


def parse_respondent(line: str) -> Respondent:
    """Разобрать строку «ФИО,возраст»."""
    name, age = line.rsplit(",", 1)
    return Respondent(name.strip(), int(age))


def main() -> None:
    """Прочитать границы из аргументов и респондентов из stdin."""
    grouper = AgeGrouper([int(x) for x in sys.argv[1:]])
    people = []
    for line in sys.stdin:
        line = line.strip()
        if line == "END":
            break
        if line:
            people.append(parse_respondent(line))
    for row in grouper.format(people):
        print(row)


if __name__ == "__main__":
    main()
