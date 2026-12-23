"""Isolated circulation desk with a controllable day counter."""
from fastapi import FastAPI, Header, HTTPException

app = FastAPI(title="Circulation")
loans = {}
day = 0


@app.post("/clock/{days}")
def advance(days: int, x_key: str = Header("")):
    global day
    if x_key != "desk":
        raise HTTPException(403, "Staff only")
    if days < 1:
        raise HTTPException(422, "Positive days required")
    day += days
    return {"day": day}


def borrower(key):
    if key not in ("amy", "sam"):
        raise HTTPException(401)
    return key


def lookup(book, key):
    member = borrower(key)
    if book not in loans:
        raise HTTPException(404, "No loan")
    if loans[book]["member"] != member:
        raise HTTPException(403, "Wrong member")
    return loans[book]


@app.post("/loans/{book}", status_code=201)
def checkout(book: str, x_key: str = Header("")):
    user = borrower(x_key)
    if book not in ("atlas", "dune", "emma"):
        raise HTTPException(404, "Unknown book")
    if book in loans:
        raise HTTPException(409, "Unavailable")
    if sum(r["member"] == user for r in loans.values()) >= 2:
        raise HTTPException(409, "Limit")
    loans[book] = dict(member=user, due=day + 14, renewed=False)
    return loans[book]


@app.get("/loans/{book}")
def status(book: str, x_key: str = Header("")):
    return lookup(book, x_key)


@app.patch("/loans/{book}")
def renew(book: str, x_key: str = Header("")):
    loan = lookup(book, x_key)
    if loan["renewed"]:
        raise HTTPException(409, "Renewal limit")
    if day > loan["due"]:
        raise HTTPException(409, "Overdue")
    loan["due"] += 7
    loan["renewed"] = True
    return loan


@app.delete("/loans/{book}")
def checkin(book: str, x_key: str = Header("")):
    loan = lookup(book, x_key)
    del loans[book]
    return {"fee": min(20, max(0, day - loan["due"]) * 2)}
