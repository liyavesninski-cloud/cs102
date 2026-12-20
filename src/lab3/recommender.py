"""Рекомендательная система фильмов для кинотеатра «Сокол»."""

from pathlib import Path
from typing import Dict, List, Optional

MOVIES_PATH = Path(__file__).with_name("movies.txt")
HISTORY_PATH = Path(__file__).with_name("history.txt")


class Recommender:
    """Рекомендует фильм по истории просмотров пользователя."""

    def __init__(self, movies: Dict[int, str], histories: List[List[int]], weighted: bool = False) -> None:
        self.movies = movies
        self.histories = histories
        self.weighted = weighted

    @classmethod
    def from_files(cls, movies_path: Path = MOVIES_PATH, history_path: Path = HISTORY_PATH, weighted: bool = False):
        """Создать рекомендатель, прочитав данные из файлов."""
        movies: Dict[int, str] = {}
        with open(movies_path, encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if line:
                    movie_id, title = line.split(",", 1)
                    movies[int(movie_id)] = title
        histories: List[List[int]] = []
        with open(history_path, encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if line:
                    histories.append([int(x) for x in line.split(",")])
        return cls(movies, histories, weighted)

    def recommend(self, watched: List[int]) -> Optional[str]:
        """Вернуть название рекомендованного фильма или None."""
        user = set(watched)
        if not user:
            return None
        scores: dict[int, float] = {}
        for history in self.histories:
            share = len(user & set(history)) / len(user)
            if share < 0.5:
                continue
            weight = share if self.weighted else 1
            for movie_id in history:
                if movie_id not in user:
                    scores[movie_id] = scores.get(movie_id, 0) + weight
        if not scores:
            return None
        best_id = max(scores, key=lambda m: scores[m])
        return self.movies.get(best_id)


def main() -> None:
    """Прочитать просмотры пользователя и вывести рекомендацию."""
    recommender = Recommender.from_files()
    watched = [int(x) for x in input().split(",") if x.strip()]
    result = recommender.recommend(watched)
    print(result if result else "Нет рекомендаций")


if __name__ == "__main__":
    main()
