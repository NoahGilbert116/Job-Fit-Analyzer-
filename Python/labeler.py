"""Local labeling form for the 30 postings.

Run from the project folder:  python3 Python/labeler.py
It opens http://127.0.0.1:8765 in your browser. Only your own computer can reach it.

Every choice is saved to labels.csv (posting_id,skill,need) as you go.
Nothing is pre-filled or suggested: every label is yours.
Per-posting notes and "done" marks are kept in labeler_progress.json.
Stop it with Ctrl+C.
"""
import csv
import io
import json
import os
import sys
import tempfile
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent
LABELS = ROOT / "labels.csv"
PROGRESS = ROOT / "labeler_progress.json"
PAGE = HERE / "labeler.html"
NEEDS = ("required", "preferred")
PORT = 8765


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{k.strip(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]


SKILLS = [r["skill"] for r in read_csv(ROOT / "skills.csv")]
POSTINGS = [
    {"id": int(r["posting_id"]), "company": r["company"], "title": r["title"],
     "url": r["url"], "split": r["split"]}
    for r in read_csv(ROOT / "postings.csv")
]
IDS = {p["id"] for p in POSTINGS}


def write_atomic(path, text):
    """Write to a temp file, then swap it in, so a crash never leaves a half-written file."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix="." + path.name, suffix=".tmp")
    with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def load_labels():
    return [r for r in read_csv(LABELS) if r.get("posting_id")] if LABELS.exists() else []


def load_progress():
    if PROGRESS.exists():
        return json.loads(PROGRESS.read_text(encoding="utf-8"))
    return {"done": [], "notes": {}}


def save_posting(pid, choices, done, note):
    # Keep every other posting's rows exactly as they are; replace this posting's rows.
    rows = [r for r in load_labels() if r["posting_id"] != str(pid)]
    rows += [{"posting_id": str(pid), "skill": s, "need": n} for s, n in choices.items()]
    order = {s: i for i, s in enumerate(SKILLS)}

    def key(r):
        try:
            return (int(r["posting_id"]), order.get(r["skill"], len(SKILLS)))
        except ValueError:
            return (10**9, 0)

    rows.sort(key=key)
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=["posting_id", "skill", "need"], lineterminator="\n",
                       extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    write_atomic(LABELS, out.getvalue())

    prog = load_progress()
    done_set = set(prog.get("done", []))
    (done_set.add if done else done_set.discard)(pid)
    prog["done"] = sorted(done_set)
    notes = prog.setdefault("notes", {})
    if note.strip():
        notes[str(pid)] = note
    else:
        notes.pop(str(pid), None)
    write_atomic(PROGRESS, json.dumps(prog, indent=2) + "\n")


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, ctype="application/json"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            return self.send(200, PAGE.read_bytes(), "text/html")
        if self.path == "/api/state":
            labels = {}
            for r in load_labels():
                labels.setdefault(r["posting_id"], {})[r["skill"]] = r["need"]
            return self.send(200, json.dumps({
                "skills": SKILLS, "postings": POSTINGS,
                "labels": labels, "progress": load_progress()}))
        if self.path.startswith("/api/text/"):
            pid = self.path.rsplit("/", 1)[-1]
            f = ROOT / "text" / f"{pid}.txt"
            if pid.isdigit() and int(pid) in IDS and f.exists():
                return self.send(200, f.read_text(encoding="utf-8", errors="replace"), "text/plain")
            return self.send(404, f"No file text/{pid}.txt", "text/plain")
        self.send(404, "Not found", "text/plain")

    def do_POST(self):
        if self.path != "/api/save":
            return self.send(404, "Not found", "text/plain")
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            pid = int(body["id"])
            choices = body.get("labels", {})
            if pid not in IDS:
                raise ValueError(f"unknown posting {pid}")
            for s, n in choices.items():
                if s not in SKILLS:
                    raise ValueError(f"unknown skill {s!r}")
                if n not in NEEDS:
                    raise ValueError(f"bad need {n!r}")
            save_posting(pid, choices, bool(body.get("done")), str(body.get("note", "")))
        except (ValueError, KeyError, json.JSONDecodeError) as e:
            return self.send(400, json.dumps({"error": str(e)}))
        self.send(200, json.dumps({"ok": True}))

    def log_message(self, *args):
        pass  # keep the terminal quiet


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}"
    print(f"Labeling form running at {url}  (Ctrl+C to stop)")
    print(f"Saving to {LABELS}")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped. Your labels are in labels.csv.")
