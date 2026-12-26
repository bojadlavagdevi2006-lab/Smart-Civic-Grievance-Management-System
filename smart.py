"""Repeat Problem Detector and Smart Work Route."""
from math import asin, cos, radians, sin, sqrt

from flask import abort, render_template_string, session

REPEATS = """{% extends "base.html" %}{% block content %}
<h1>Repeat problems</h1><p>A problem that returned near a resolved one. The earlier fix may not have lasted.</p>
{% for new, old, metres in rows %}<section class="late"><h2>{{ new.category }}: {{ new.code }}</h2>
<p>{{ new.description }}</p><p>{{ metres }} m from resolved complaint {{ old.code }}: {{ old.description }}</p></section>
{% else %}<section>No repeat problems found.</section>{% endfor %}{% endblock %}"""

ROUTE = """{% extends "base.html" %}{% block content %}
<h1>Smart work route</h1><p>High urgency first, then the nearest next stop. Distances are straight lines.</p>
{% for r, metres in stops %}<section><h2>Stop {{ loop.index }}: {{ r.category }}</h2>
<p>{{ r.code }}, {{ r.urgency }} urgency{% if metres is not none %}, {{ metres }} m from previous stop{% endif %}</p>
<p>{{ r.description }}</p><a class="btn" target="_blank" href="https://www.google.com/maps?q={{ r.lat }},{{ r.lon }}">Open map</a></section>
{% else %}<section>No assigned complaints with location. Sign in on the Worker page first.</section>{% endfor %}{% endblock %}"""


def metres_between(a, b):
    lat1, lon1, lat2, lon2 = map(radians, (a["lat"], a["lon"], b["lat"], b["lon"]))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return round(12_742_000 * asin(sqrt(h)))


def plan(rows):
    stops, last = [], None
    for level in ("High", "Medium", "Low"):
        waiting = [r for r in rows if r["urgency"] == level]
        while waiting:
            nxt = min(waiting, key=lambda r: metres_between(last, r) if last else r["id"])
            waiting.remove(nxt)
            stops.append((nxt, metres_between(last, nxt) if last else None))
            last = nxt
    return stops


def register(app, db):
    @app.route("/repeats")
    def repeats():
        if not session.get("admin"):
            abort(403)
        rows = db().execute("SELECT * FROM complaints WHERE lat IS NOT NULL ORDER BY id").fetchall()
        found = []
        for position, new in enumerate(rows):
            for old in rows[:position]:
                if (old["status"] == "Resolved" and new["status"] != "Resolved"
                        and old["category"] == new["category"] and metres_between(new, old) <= 100):
                    found.append((new, old, metres_between(new, old)))
                    break
        return render_template_string(REPEATS, rows=found)

    @app.route("/route")
    def work_route():
        db().execute("CREATE TABLE IF NOT EXISTS assignments(complaint_id INTEGER PRIMARY KEY, worker TEXT, note TEXT)")
        rows = db().execute("""SELECT c.* FROM complaints c JOIN assignments a ON a.complaint_id=c.id
                               WHERE a.worker=? AND c.status!='Resolved' AND c.lat IS NOT NULL""",
                            (session.get("worker"),)).fetchall()
        return render_template_string(ROUTE, stops=plan(rows))