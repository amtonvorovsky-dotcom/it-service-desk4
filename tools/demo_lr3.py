"""Run from the project root with Flask stopped. Only the new demo ticket is deleted."""
import json
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / "backend/.env")
sys.path.insert(0, str(ROOT / "backend"))
from app import create_app

repo = create_app().extensions["repository"]
assert repo.health()["storage"] == "mysql"
base = "http://127.0.0.1:5000/api/"


@contextmanager
def server():
    proc = subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run",
                             "--no-reload", "--port", "5000"], cwd=ROOT / "backend")
    try:
        for _ in range(80):
            if proc.poll() is not None:
                raise RuntimeError("Flask did not start")
            try:
                with urlopen(base + "health", timeout=2) as response:
                    health = json.load(response)
                break
            except OSError:
                time.sleep(0.1)
        else:
            raise TimeoutError("Flask")
        assert health["storage"] == "mysql" and proc.poll() is None
        print("Flask PID", proc.pid, "GET /api/health", health)
        yield
    finally:
        proc.terminate()
        proc.wait()
        print("Flask PID", proc.pid, "stopped")


def request(method, path, status=200, data=None, query=None):
    url = base + path + ("?" + urlencode(query) if query else "")
    body = json.dumps(data).encode() if data else None
    try:
        response = urlopen(Request(url, body, {"Content-Type": "application/json"},
                                   method=method), timeout=10)
    except HTTPError as exc:
        response = exc
    with response:
        print(method, "/api/" + path, query or "", "HTTP", response.status)
        if response.headers.get("Location"):
            print("Location:", response.headers["Location"])
        assert response.status == status
        return json.load(response) if status != 204 else None


def sql(statement, args=()):
    with repo.transaction() as cur:
        cur.execute(statement, args)
        return cur.fetchall()


def counts():
    return sql("SELECT (SELECT COUNT(*) FROM tickets) AS tickets, "
               "(SELECT COUNT(*) FROM ticket_events) AS events")[0]


print(sql("SELECT VERSION() AS MySQL, DATABASE() AS db, CURRENT_USER() AS account")[0])
print([next(iter(x.values())) for x in sql("SHOW TABLES")])
for row in sql("SELECT t.id, t.title, e.name FROM tickets t "
               "JOIN equipment e ON e.id=t.equipment_id ORDER BY t.id"):
    print(*row.values(), sep=" | ")
payload = json.loads((ROOT / "requests/create-ticket.json").read_text(encoding="utf-8"))
with server():
    items = request("GET", "tickets")
    print("IDs:", [x["id"] for x in items])
    grouped = sql("SELECT status, COUNT(*) AS n FROM tickets GROUP BY status")
    print("GROUP BY:", grouped)
    stats = request("GET", "stats")
    print(stats)
    assert stats["total"] == len(items) == sum(x["n"] for x in grouped)
    assert {k: v for k, v in stats["byStatus"].items() if v} == {x["status"]: x["n"] for x in grouped}
    for status, q in [("in_progress", "НЕ"), ("new", "проектор")]:
        result = request("GET", "tickets", query={"status": status, "q": q})
        print("IDs:", [x["id"] for x in result])
    before = counts()
    print("Before:", before)
    error = request("POST", "tickets", 400, dict(payload, equipmentId=999))
    print(error["error"])
    print("After:", counts())
    assert error["error"]["code"] == "EQUIPMENT_NOT_FOUND" and counts() == before
    ticket = request("POST", "tickets", 201, payload)
    path = "tickets/" + str(ticket["id"])
    print(ticket["id"], ticket["title"], ticket["equipmentName"], ticket["status"])
with server():
    saved = request("GET", path)
    assert saved == ticket
    print("Identical JSON:", saved == ticket)
    updated = request("PATCH", path, 200, {"status": "in_progress"})
    print("status:", updated["status"])
    assert updated["status"] == "in_progress"
    history = request("GET", path + "/events")
    for item in history:
        print(item["action"], item["message"])
    assert [x["action"] for x in history] == ["updated", "created"]
    request("DELETE", path, 204)
    request("GET", path, 404)
    left = sql("SELECT COUNT(*) AS n FROM ticket_events WHERE ticket_id=%s", (ticket["id"],))[0]["n"]
    print("Events left:", left)
    print("Final:", counts())
    assert left == 0 and counts() == before
