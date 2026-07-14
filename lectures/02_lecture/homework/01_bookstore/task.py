"""
01_bookstore — CRUD API для книжного магазина 📚

Спроектируйте REST API для управления каталогом книг.

Спецификация эндпоинтов (ничего не менять — тесты завязаны на них):

    GET    /books              — список книг (с опциональной фильтрацией)
    GET    /books/{id}         — одна книга по id
    POST   /books              — создать книгу
    PUT    /books/{id}         — полностью обновить книгу
    DELETE /books/{id}         — удалить книгу
    GET    /books/search       — поиск книг по названию или автору

    # Дополнительно — категории
    GET    /categories         — список категорий
    POST   /categories         — создать категорию

Требования к реализации:
    1. Используйте FastAPI + Pydantic
    2. Храните данные в памяти (глобальный список/словарь)
    3. Правильные HTTP-статусы:
        - 200 — успешный GET, PUT
        - 201 — успешный POST
        - 204 — успешный DELETE
        - 404 — ресурс не найден
        - 409 — конфликт (например, дубликат)
        - 422 — невалидные данные (Pydantic сам это делает)
    4. Валидация полей через Pydantic Field:
        - title:  не пустой, до 100 символов
        - author: не пустой, до 100 символов
        - year:   ≥ 0, до 2025
        - isbn:   строка 10 или 13 цифр (978-5-xxx...)
        - price:  > 0
        - category_id: опционально, ссылка на категорию
    5. Кастомная обработка ошибок:
        - BookNotFoundException → 404 c {"detail": "Book not found", "code": "NOT_FOUND"}
        - DuplicateIsbnException → 409 c {"detail": "...", "code": "DUPLICATE_ISBN"}
    6. Поиск /books/search?query=... — ищет по title и author (case-insensitive)
    7. Фильтрация GET /books?category_id=N&year=2024
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
from typing import Optional

# ═══════════════════════════════════════════════════════════
# МОДЕЛИ
# ═══════════════════════════════════════════════════════════


class Category(BaseModel):
    """Доменная модель категории. Возвращается в ответах."""

    id: int
    name: str = Field(min_length=1, max_length=50)


class CategoryCreate(BaseModel):
    """Модель для создания категории (без id, лишние поля запрещены)."""

    name: str = Field(min_length=1, max_length=50)

    model_config = {"extra": "forbid"}


class Book(BaseModel):
    """Доменная модель книги. Возвращается в ответах GET/PUT."""

    id: int
    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=100)
    year: int = Field(ge=0, le=2025)
    isbn: str
    price: float = Field(gt=0)
    category_id: Optional[int] = None


class BookCreate(BaseModel):
    """Модель для создания/обновления книги (без id — сервер сгенерирует)."""

    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=100)
    year: int = Field(ge=0, le=2025)
    isbn: str
    price: float = Field(gt=0)
    category_id: Optional[int] = None

    @field_validator("isbn")
    @classmethod
    def validate_isbn(cls, v: str) -> str:
        if not v.isdigit():
            raise ValueError("ISBN must contain only digits")
        if len(v) not in (10, 13):
            raise ValueError("ISBN must be 10 or 13 digits")
        return v


# ═══════════════════════════════════════════════════════════
# ИСКЛЮЧЕНИЯ
# ═══════════════════════════════════════════════════════════



class BookNotFoundException(HTTPException):
    """404 — книга не найдена."""

    # TODO: реализуйте
    def __init__(self):
        super().__init__(status_code=404)

class DuplicateIsbnException(HTTPException):
    """409 — ISBN уже существует."""

    # TODO: реализуйте
    def __init__(self, isbn: str):
        self.isbn = isbn
        super().__init__(status_code=409)

# ═══════════════════════════════════════════════════════════
# ПРИЛОЖЕНИЕ
# ═══════════════════════════════════════════════════════════

app = FastAPI(title="Bookstore API")

# Хранилище
BOOKS: list[dict] = []
CATEGORIES: list[dict] = []
_next_book_id = 1
_next_category_id = 1

@app.exception_handler(BookNotFoundException)
async def book_not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": "Book not found", "code": "NOT_FOUND"}
    )

@app.exception_handler(DuplicateIsbnException)
async def duplicate_isbn_handler(request, exc):
    return JSONResponse(
        status_code=409,
        content={"detail": f"Book with ISBN '{exc.isbn}' already exists", "code": "DUPLICATE_ISBN"}
    )

# ═══════════════════════════════════════════════════════════
# КАТЕГОРИИ
# ═══════════════════════════════════════════════════════════


@app.get("/categories")
def list_categories():
    """GET /categories — список всех категорий."""
    # TODO: реализуйте
    return CATEGORIES


@app.post("/categories", status_code=201)
def create_category(category: CategoryCreate):
    """POST /categories — создать категорию."""
    # TODO: реализуйте
    global _next_category_id
    for c in CATEGORIES:
        if c["name"].lower() == category.name.lower():
            raise HTTPException(status_code=409, detail="Category name already exists")
    new_cat = {"id": _next_category_id, "name": category.name}
    CATEGORIES.append(new_cat)
    _next_category_id += 1
    return new_cat


# ═══════════════════════════════════════════════════════════
# CRUID КНИГ
# ═══════════════════════════════════════════════════════════


@app.get("/books")
def list_books(category_id: Optional[int] = None, year: Optional[int] = None):
    """GET /books — список книг. Опциональная фильтрация по category_id и year."""
    # TODO: реализуйте
    result = BOOKS[:]  # копия
    if category_id is not None:
        result = [b for b in result if b.get("category_id") == category_id]
    if year is not None:
        result = [b for b in result if b.get("year") == year]
    return result


@app.get("/books/search")
def search_books(query: str):
    """GET /books/search?query=... — поиск по title и author (case-insensitive)."""
    # TODO: реализуйте
    q = query.lower()
    result = []
    for book in BOOKS:
        if q in book["title"].lower() or q in book["author"].lower():
            result.append(book)
    return result


@app.get("/books/{book_id}")
def get_book(book_id: int):
    """GET /books/{id} — одна книга."""
    # TODO: реализуйте
    return find_book_by_id(book_id)

def find_book_by_id(book_id: int) -> dict:
    """Вспомогательная функция: возвращает книгу или бросает 404."""
    for book in BOOKS:
        if book["id"] == book_id:
            return book
    raise BookNotFoundException()


@app.post("/books", status_code=201)
def create_book(book: BookCreate):
    """POST /books — создать книгу.

    Проверять уникальность ISBN. Если дубликат — DuplicateIsbnException.
    """
    # TODO: реализуйте
    global _next_book_id
    if is_isbn_duplicate(book.isbn):
        raise DuplicateIsbnException(book.isbn)
    new_book = book.model_dump()  # превращаем в dict
    new_book["id"] = _next_book_id
    BOOKS.append(new_book)
    _next_book_id += 1
    return new_book

def is_isbn_duplicate(isbn: str, exclude_id: Optional[int] = None) -> bool:
    """Проверяет, существует ли книга с таким ISBN (кроме указанного id)."""
    for book in BOOKS:
        if book["isbn"] == isbn and (exclude_id is None or book["id"] != exclude_id):
            return True
    return False


@app.put("/books/{book_id}")
def update_book(book_id: int, book: BookCreate):
    """PUT /books/{id} — полностью обновить книгу."""
    # TODO: реализуйте
    existing = find_book_by_id(book_id)
    # Проверяем ISBN на дубликат, исключая текущую книгу
    if is_isbn_duplicate(book.isbn, exclude_id=book_id):
        raise DuplicateIsbnException(book.isbn)
    # Обновляем поля
    existing.update(book.model_dump())
    return existing


@app.delete("/books/{book_id}", status_code=204)
def delete_book(book_id: int):
    """DELETE /books/{id} — удалить книгу."""
    # TODO: реализуйте
    book = find_book_by_id(book_id)
    BOOKS.remove(book)
    return None  # 204 No Content, тело не возвращаем
