"""Rule-based flags for suspicious complaints. It never rejects or deletes anything."""
import hashlib
import re
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path

from flask import abort, redirect, render_template_string, request, session

UPLOADS = Path(__file__).parent / "uploads"

PAGE = """{% extends "base.html" %}{% block content %}
<h1>Fraud review</h1><p>A flag means "please verify". It does not prove a complaint is false.</p>
{% for i in items %}<section class="late"><strong>{{ i.row.code }}</strong> risk score {{ i.score }}/100
<p>{{ i.row.description }}</p><ul>{% for reason in i.reasons %}<li>{{ reason }}</li>{% endfor %}</ul>
<p>Decision: <strong>{{ i.decision or "Not reviewed" }}</strong></p>
<form method="post"><input type="hidden" name="token" value="{{ token }}"><input type="hidden" name="id" value="{{ i.row.id }}">
<button name="decision" value="Genuine">Genuine</button> <button name="decision" value="Needs field check">Needs field check</button></form>
</section>{% else %}<section>No suspicious complaints found.</section>{% endfor %}
{% endblock %}"""


def photo_hash(name):
    path = UPLOADS / name if name else None
    return hashlib.sha256(path.read_bytes()).hexdigest() if path and path.exists() else None


def check(row, others, hashes):
    """Return (score, reasons) for one complaint."""
    text = row["description"].lower().strip()
    score, reasons = 0, []

    def flag(points, reason):
        nonlocal score
        score += points
        reasons.append(reason)

    if any(SequenceMatcher(None, text, o["description"].lower().strip()).ratio() > 0.9 for o in others):
        flag(40, "Text is almost the same as another complaint")
    mine = hashes.get(row["id"])
    if mine and any(hashes.get(o["id"]) == mine for o in others):
        flag(40, "Same photo is used in another complaint")
    words = text.split()
    if re.search(r"(.)\1{5,}", text) or (len(words) >= 5 and len(set(words)) / len(words) < 0.4):
        flag(35, "Repeated letters or words")
    if re.search(r"https?://|www\.", text):
        flag(30, "Contains a web link")
    if re.search(r"\b(test|testing|asdf|dummy|fake)\b", text):
        flag(30, "Looks like a test entry")
    if row["lat"] is not None:
        created = datetime.fromisoformat(row["created"])
        burst = sum(o["lat"] is not None
                    and abs(o["lat"] - row["lat"]) < 0.0005 and abs(o["lon"] - row["lon"]) < 0.0005
                    and abs((datetime.fromisoformat(o["created"]) - created).total_seconds()) < 600
                    for o in others)
        if burst >= 3:
            flag(30, "Many complaints from one spot within 10 minutes")
    return min(score, 100), reasons


def register(app, db):
    @app.route("/fraud", methods=["GET", "POST"])
    def fraud_review():
        if not session.get("admin"):
            abort(403)
        db().execute("CREATE TABLE IF NOT EXISTS reviews(complaint_id INTEGER PRIMARY KEY, decision TEXT, reviewed TEXT DEFAULT CURRENT_TIMESTAMP)")
        if request.method == "POST":
            decision = request.form.get("decision")
            if decision not in ("Genuine", "Needs field check"):
                abort(400)
            db().execute("INSERT OR REPLACE INTO reviews(complaint_id, decision) VALUES(?,?)",
                         (request.form.get("id", type=int), decision))
            db().commit()
            return redirect("/fraud")
        rows = db().execute("SELECT * FROM complaints ORDER BY id").fetchall()
        decisions = dict(db().execute("SELECT complaint_id, decision FROM reviews").fetchall())
        hashes = {r["id"]: photo_hash(r["photo"]) for r in rows}
        items = []
        for position, row in enumerate(rows):
            # compare only with EARLIER complaints, so the first one is not flagged as a copy
            score, reasons = check(row, rows[:position], hashes)
            if score >= 30:
                items.append({"row": row, "score": score, "reasons": reasons, "decision": decisions.get(row["id"])})
        items.sort(key=lambda i: i["score"], reverse=True)
        return render_template_string(PAGE, items=items)