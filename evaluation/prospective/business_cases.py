"""Calibrated reference scenarios. HTTP helpers below are only for the calibration tests."""
import json
from pathlib import Path

BASE = "http://127.0.0.1:8000"
WAREHOUSE = ("Initially there are no orders, eight lamp units and two desk units. "
             "Use X-Key alice or bob for orders. POST /orders/{ref} reserves stock using a new "
             "reference and JSON sku and units. GET /stock/{sku} returns available. DELETE cancels. ")
LIBRARY = ("Initially no loans, day zero, books atlas, dune and emma. Use header X-Key amy or sam. "
           "POST /loans/{book} borrows, PATCH renews and DELETE returns. "
           "POST /clock/{days} with X-Key desk advances time. ")

def build():
    cases = []
    def add(text, test, old, new):
        warehouse = len(cases) < 16
        cid = ("W" if warehouse else "L") + f"{len(cases)%16+1:02d}"
        helper = ("r = lambda method,path,key='',**kw: requests.request(method,BASE+path,headers={'X-Key':key},timeout=3,**kw); "
                  "o = lambda ref='a',n=2,s='lamp',k='alice': r('POST','/orders/'+ref,k,json=dict(sku=s,units=n)); "
                  "b = lambda book='atlas',k='amy': r('POST','/loans/'+book,k); "
                  "t = lambda n: r('POST','/clock/'+str(n),'desk'); "
                  "a = lambda method: r(method,'/loans/atlas','amy'); ")
        cases.append(dict(id=cid, service="warehouse" if warehouse else "library",
                          precise=(WAREHOUSE if warehouse else LIBRARY)+text,
                          reference=helper+test, mutants=[dict(id=cid+"-fault", old=old, new=new)]))

    add("A reservation without a key must return 401.", "assert o(k='').status_code==401",
        "if key not in", "if key and key not in")
    add("Bob must receive 403 when reading Alice's reservation.", "o(); assert r('GET','/orders/a','bob').status_code==403",
        'if orders[ref]["owner"] != user:', 'if False:')
    add("Reading an unknown reservation with a valid key must return 404.", "assert r('GET','/orders/a','alice').status_code==404",
        "if ref not in orders:", "if False:")
    add("GET stock for an unknown SKU must return 404.", "assert r('GET','/stock/ink').status_code==404",
        "if sku not in stock:", "if False:")
    add("An existing order reference cannot be reused. A duplicate POST returns 409.", "o(); assert o().status_code==409",
        "if ref in orders:", "if False:")
    add("Reserving a SKU absent from the catalog returns 404.", "assert o(s='ink').status_code==404",
        '404, "Unknown SKU"', '409, "Unknown SKU"')
    add("Reject a zero quantity reservation with 422.", "assert o(n=0).status_code==422",
        "order.units < 1", "order.units < 0")
    add("Reserving three desk units exceeds availability and returns 409.", "assert o(n=3,s='desk').status_code==409",
        "order.units > stock[order.sku]", "order.units > stock[order.sku]+1")
    add("A lamp reservation for three units reduces available lamp stock to five.",
        "o(n=3); assert r('GET','/stock/lamp').json()['available']==5", " -= order.units", " -= 1")
    add("A new reservation must be retrievable by its owner with state held.", "o(); assert r('GET','/orders/a','alice').json()['state']=='held'",
        'state="held"', 'state="pending"')
    add("Shipping a held order by POST must persist state shipped on GET.",
        "o(); r('POST','/orders/a/ship','alice'); assert r('GET','/orders/a','alice').json()['state']=='shipped'",
        'order["state"] = "shipped"', 'order["state"] = "held"')
    add("A second shipment attempt on the same reservation returns 409.",
        "o(); r('POST','/orders/a/ship','alice'); assert r('POST','/orders/a/ship','alice').status_code==409",
        'order["state"] != "held"', 'order["state"] == "cancelled"')
    add("A shipped reservation cannot be cancelled. DELETE must return 409.",
        "o(); r('POST','/orders/a/ship','alice'); assert r('DELETE','/orders/a','alice').status_code==409",
        'if order["state"] == "shipped":', 'if False:')
    add("A second cancellation on the same order must return 409.",
        "o(); r('DELETE','/orders/a','alice'); assert r('DELETE','/orders/a','alice').status_code==409",
        'if order["state"] == "cancelled":', 'if False:')
    add("Cancelling a reservation restores the entire reserved quantity to stock.",
        "o(); r('DELETE','/orders/a','alice'); assert r('GET','/stock/lamp').json()['available']==8",
        '+= order["units"]', '+= 0')
    add("After cancellation the owner can still read the order with state cancelled.",
        "o(); r('DELETE','/orders/a','alice'); assert r('GET','/orders/a','alice').json()['state']=='cancelled'",
        'order["state"] = "cancelled"', 'order["state"] = "held"')
    add("A borrower must receive 403 when advancing the clock.", "assert r('POST','/clock/2','amy').status_code==403",
        'if x_key != "desk":', 'if False:')
    add("The desk must receive 422 when advancing by zero days.", "assert t(0).status_code==422",
        "days < 1", "days < 0")
    add("Advances by two then three days must give day five in the second response.",
        "t(2); assert t(3).json()['day']==5", "day += days", "day = days")
    add("A checkout with an invalid member key must return 401.", "assert b(k='unknown').status_code==401",
        "if key not in", "if False and key not in")
    add("Reading a book loan before checkout must return 404.", "assert a('GET').status_code==404",
        '404, "No loan"', '409, "No loan"')
    add("Sam must receive 403 if attempting to return Amy's loan.", "b(); assert r('DELETE','/loans/atlas','sam').status_code==403",
        'if loans[book]["member"] != member:', 'if False:')
    add("Checkout of a book outside the catalog must return 404.", "assert b('hamlet').status_code==404",
        '404, "Unknown book"', '422, "Unknown book"')
    add("If Amy has borrowed atlas, Sam cannot borrow it concurrently and receives 409.", "b(); assert b(k='sam').status_code==409",
        "if book in loans:", "if False:")
    add("A member can borrow two distinct books but a third concurrent checkout returns 409.",
        "b(); b('dune'); assert b('emma').status_code==409", ">= 2:", "> 2:")
    add("Checkout on day three sets the due field to day seventeen.", "t(3); assert b().json()['due']==17",
        "due=day + 14", "due=14")
    add("Only one renewal per loan is allowed. A second renewal returns 409.", "b(); a('PATCH'); assert a('PATCH').status_code==409",
        'if loan["renewed"]:', 'if False:')
    add("Renewing a loan on day fifteen after checkout on day zero is overdue and returns 409.",
        "b(); t(15); assert a('PATCH').status_code==409", 'day > loan["due"]', 'day > loan["due"]+1')
    add("Renewing a new loan extends its due field by seven days, visible on GET.",
        "d=b().json()['due']; a('PATCH'); assert a('GET').json()['due']==d+7", 'loan["due"] += 7', 'loan["due"] += 1')
    add("After Amy returns a book, Sam can immediately borrow it with status 201.",
        "b(); a('DELETE'); assert b(k='sam').status_code==201", "del loans[book]", "pass")
    add("A return on day seventeen for a loan made on day zero has fee six, two units per day after day fourteen.",
        "b(); t(17); assert a('DELETE').json()['fee']==6", " * 2)", " * 1)")
    add("The return fee cannot exceed twenty units. A book borrowed on day zero and returned on day forty incurs exactly twenty.",
        "b(); t(40); assert a('DELETE').json()['fee']==20", "min(20,", "min(200,")
    assert len(cases) == 32
    for case in cases:
        src = Path(__file__).with_name(case["service"]+".py").read_text(encoding="utf8")
        m = case["mutants"][0]
        assert src.count(m["old"]) == 1, case["id"]
        compile(src.replace(m["old"], m["new"]), case["id"], "exec")
    return dict(base_url=BASE, cases=cases)


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
