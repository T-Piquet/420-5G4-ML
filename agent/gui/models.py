from dataclasses import dataclass


@dataclass(frozen=True)
class BookView:
    title: str
    author: str
    isbn: str
    is_available: bool
    borrower_id: str


@dataclass(frozen=True)
class UserView:
    name: str
    user_id: str
    borrowed_books: tuple[str, ...]


@dataclass(frozen=True)
class Stats:
    users: int
    available_books: int
    borrowed_books: int
