"""Reservation service for an isolated test fixture. Keys are synthetic identities."""
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Stock reservations")
stock = {"lamp": 8, "desk": 2}
orders = {}


class Order(BaseModel):
    sku: str
    units: int


def identity(key):
    if key not in ("alice", "bob"):
        raise HTTPException(401)
    return key


def own(ref, key):
    user = identity(key)
    if ref not in orders:
        raise HTTPException(404)
    if orders[ref]["owner"] != user:
        raise HTTPException(403)
    return orders[ref]


@app.get("/stock/{sku}")
def balance(sku: str):
    if sku not in stock:
        raise HTTPException(404)
    return {"available": stock[sku]}


@app.post("/orders/{ref}", status_code=201)
def reserve(ref: str, order: Order, x_key: str = Header("")):
    user = identity(x_key)
    if ref in orders:
        raise HTTPException(409, "Duplicate")
    if order.sku not in stock:
        raise HTTPException(404, "Unknown SKU")
    if order.units < 1:
        raise HTTPException(422)
    if order.units > stock[order.sku]:
        raise HTTPException(409, "Not enough stock")
    stock[order.sku] -= order.units
    orders[ref] = dict(owner=user, sku=order.sku, units=order.units, state="held")
    return orders[ref]


@app.get("/orders/{ref}")
def read(ref: str, x_key: str = Header("")):
    return own(ref, x_key)


@app.post("/orders/{ref}/ship")
def ship(ref: str, x_key: str = Header("")):
    order = own(ref, x_key)
    if order["state"] != "held":
        raise HTTPException(409, "Cannot ship")
    order["state"] = "shipped"
    return order


@app.delete("/orders/{ref}")
def release(ref: str, x_key: str = Header("")):
    order = own(ref, x_key)
    if order["state"] == "shipped":
        raise HTTPException(409, "Already shipped")
    if order["state"] == "cancelled":
        raise HTTPException(409, "Already cancelled")
    stock[order["sku"]] += order["units"]
    order["state"] = "cancelled"
    return order
