"""Решение судоку: поиск, проверка и генерация сетки."""
import pathlib
import random
import typing as tp

T = tp.TypeVar("T")


def read_sudoku(path: tp.Union[str, pathlib.Path]) -> tp.List[tp.List[str]]:
    """Прочитать Судоку из указанного файла"""
    path = pathlib.Path(path)
    with path.open(encoding="utf-8") as f:
        puzzle = f.read()
    return create_grid(puzzle)


def create_grid(puzzle: str) -> tp.List[tp.List[str]]:
    digits = [c for c in puzzle if c in "123456789."]
    grid = group(digits, 9)
    return grid


def display(grid: tp.List[tp.List[str]]) -> None:
    """Вывод Судоку"""
    width = 2
    line = "+".join(["-" * (width * 3)] * 3)
    for row in range(9):
        print("".join(grid[row][col].center(width) + ("|" if str(col) in "25" else "") for col in range(9)))
        if str(row) in "25":
            print(line)
    print()


def group(values: tp.List[T], n: int) -> tp.List[tp.List[T]]:
    """
    Сгруппировать значения values в список, состоящий из списков по n элементов
    >>> group([1,2,3,4], 2)
    [[1, 2], [3, 4]]
    >>> group([1,2,3,4,5,6,7,8,9], 3)
    [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    """
    return [values[i : i + n] for i in range(0, len(values), n)]


def get_row(grid: tp.List[tp.List[str]], pos: tp.Tuple[int, int]) -> tp.List[str]:
    """Вернуть строку сетки, в которой находится позиция pos."""
    row, _ = pos
    return grid[row]


def get_col(grid: tp.List[tp.List[str]], pos: tp.Tuple[int, int]) -> tp.List[str]:
    """Вернуть столбец сетки, в котором находится позиция pos."""
    _, col = pos
    return [row[col] for row in grid]


def get_block(grid: tp.List[tp.List[str]], pos: tp.Tuple[int, int]) -> tp.List[str]:
    """Вернуть блок 3x3, в котором находится позиция pos."""
    row, col = pos
    top = row // 3 * 3
    left = col // 3 * 3
    return [grid[r][c] for r in range(top, top + 3) for c in range(left, left + 3)]


def find_empty_positions(grid: tp.List[tp.List[str]]) -> tp.Optional[tp.Tuple[int, int]]:
    """Найти первую пустую клетку и вернуть её координаты или None."""
    for r, row in enumerate(grid):
        for c, value in enumerate(row):
            if value == ".":
                return (r, c)
    return None


def find_possible_values(grid: tp.List[tp.List[str]], pos: tp.Tuple[int, int]) -> tp.Set[str]:
    """Вернуть множество цифр, которые можно поставить в клетку pos."""
    used = set(get_row(grid, pos)) | set(get_col(grid, pos)) | set(get_block(grid, pos))
    return set("123456789") - used


def solve(grid: tp.List[tp.List[str]]) -> tp.Optional[tp.List[tp.List[str]]]:
    """Решить судоку и вернуть заполненную сетку или None, если решения нет."""
    pos = find_empty_positions(grid)
    if pos is None:
        return grid
    row, col = pos
    for value in find_possible_values(grid, pos):
        grid[row][col] = value
        solution = solve(grid)
        if solution is not None:
            return solution
    grid[row][col] = "."
    return None


def check_solution(solution: tp.List[tp.List[str]]) -> bool:
    """Проверить, что сетка заполнена верно и не содержит повторов."""
    digits = set("123456789")
    groups = []
    for i in range(9):
        groups.append(get_row(solution, (i, 0)))
        groups.append(get_col(solution, (0, i)))
    for r in (0, 3, 6):
        for c in (0, 3, 6):
            groups.append(get_block(solution, (r, c)))
    return all(len(g) == 9 and set(g) == digits for g in groups)


def generate_sudoku(n: int) -> tp.List[tp.List[str]]:
    """Сгенерировать судоку с n заполненными клетками."""
    grid = [["."] * 9 for _ in range(9)]
    digits = list("123456789")
    random.shuffle(digits)
    grid[0] = digits
    solved = solve(grid)
    if solved is None:
        raise ValueError("Cannot generate a grid")
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)
    to_clear = max(0, 81 - min(n, 81))
    for r, c in cells[:to_clear]:
        solved[r][c] = "."
    return solved


def main() -> None:
    """Прочитать файлы с судоку и напечатать их решения."""
    for fname in ["puzzle1.txt", "puzzle2.txt", "puzzle3.txt"]:
        puzzle = read_sudoku(fname)
        display(puzzle)
        answer = solve(puzzle)
        if not answer:
            print(f"Puzzle {fname} can't be solved")
        else:
            display(answer)


if __name__ == "__main__":
    main()