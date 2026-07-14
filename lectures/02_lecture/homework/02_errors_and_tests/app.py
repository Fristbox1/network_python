"""
02_errors_and_tests — сломанное приложение 🐛

Здесь есть несколько проблем. Ваша задача — найти их все и исправить.

Ваша реализация — в task.py. tests будут проверять ИСПРАВЛЕННУЮ версию.
"""

import time
from fastapi import FastAPI
from pydantic import BaseModel
import asyncio
import threading
from fastapi import FastAPI, Request, HTTPException

app = FastAPI()

ITEMS: dict[int, dict] = {}

NEXT_ID = 1
COUNTER = 0
_counter_lock = threading.Lock()


class ItemCreate(BaseModel):
    name: str


class ItemUpdate(BaseModel):
    name: str = ""

def _get_item_or_404(item_id: int) -> dict:
    item = ITEMS.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@app.get("/items")
def list_items():
    return {"items": list(ITEMS.values())}


@app.get("/items/{item_id}")
def get_item(item_id: int):
    return _get_item_or_404(item_id)


@app.post("/items", status_code=201)
def create_item(item: ItemCreate):
    global NEXT_ID
    new_item = {"id": NEXT_ID, "name": item.name}
    ITEMS[NEXT_ID] = new_item
    NEXT_ID += 1
    return new_item


@app.get("/items/{item_id}/counter")
def get_counter(item_id: int):
    global COUNTER
    # Проверяем существование item
    _get_item_or_404(item_id)
    with _counter_lock:
        COUNTER += 1
        current = COUNTER
    return {"counter": current}


@app.put("/items/{item_id}")
def update_item(item_id: int, update: ItemUpdate):
    existing = _get_item_or_404(item_id)
    existing["name"] = update.name
    return existing


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int):
    _get_item_or_404(item_id)  # проверим существование
    del ITEMS[item_id]
    return None  # 204 No Content


@app.get("/divide")
def divide(a: int, b: int):
    if b == 0:
        raise HTTPException(status_code=400, detail="Division by zero is not allowed")
    return {"result": a / b}


@app.get("/slow-sync")
async def slow_sync():
    await asyncio.sleep(1)
    return {"status": "ok"}
