from math import asin, cos, radians, sin, sqrt

from flask import abort, render_template_string, request, session

PAGE = '{% extends "base.html" %}{% block content %}BODY{% endblock %}'

REOPEN = """<h1>Reopen a complaint</h1><section><p>Use this if the problem was not really fixed.</p>
<form method="post"><input type="hidden" name="token" value="{{ token }}">
<input name="code" placeholder="Tracking code" required> <input name="reason" maxlength="300" placeholder="What is still wrong?" required>
<button>Reopen</button></form><p><strong>{{ message }}</strong></p></section>"""

NEARBY = """<h1>Problems near me</h1><section><button type="button" id="go">Use my location</button> <span id="info"></span></section>
{% for d, r in rows %}<section><strong>{{ r.category }}</strong><p>{{ r.status }}, about {{ d }} m away</p></section>
{% else %}<section>{{ "No open problems within 1 km." if searched else "Share your location to search." }}</section>{% endfor %}
<script>document.getElementById("go").onclick = () => navigator.geolocation.getCurrentPosition(
 p => location.href = "/nearby?lat=" + p.coords.latitude.toFixed(3) + "&lon=" + p.coords.longitude.toFixed(3),
 () => document.getElementById("info").textContent = "Location not available");</script>"""

AUDIT = """<h1>Admin activity log</h1>
{% for r in rows %}<section><strong>{{ r.action }}</strong> {{ r.details }}<br><small>{{ r.created }} UTC</small></section>
{% else %}<section>No actions recorded yet.</section>{% endfor %}"""


def distance_m(a, b, c, d):
    a, b, c, d = map(radians, (a, b, c, d))
    h = sin((c - a) / 2) ** 2 + cos(a) * cos(c) * sin((d - b) / 2) ** 2
    return 12_742_000 * asin(sqrt(h))


def register(app, db):
    def show(body, **values):
        return render_template_string(PAGE.replace("BODY", body), **values)

    def make_log():
        db().execute("CREATE TABLE IF NOT EXISTS audit(action TEXT, details TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)")

    @app.after_request
    def record(response):
        names = {"/admin": "Updated complaint", "/assign": "Assigned worker", "/notices": "Published notice"}
        if (request.method == "POST" and request.path in names and session.get("admin")
                and response.status_code < 400 and "password" not in request.form):
            make_log()
            details = ", ".join(f"{k}: {v}" for k, v in request.form.items() if k != "token")
            db().execute("INSERT INTO audit(action, details) VALUES(?,?)", (names[request.path], details[:300]))
            db().commit()
        return response

    @app.route("/reopen", methods=["GET", "POST"])
    def reopen():
        message = ""
        if request.method == "POST":
            code = request.form.get("code", "").strip().upper()
            reason = request.form.get("reason", "").strip()[:300]
            row = db().execute("SELECT id FROM complaints WHERE code=? AND status='Resolved'", (code,)).fetchone()
            if row and reason:
                db().execute("UPDATE complaints SET status='Submitted', description=description || ? WHERE id=?",
                             (f" Reopened: {reason}", row["id"]))
                db().commit()
                message = "Complaint reopened. The admin can review it."
            else:
                message = "Only a resolved complaint with a correct code can be reopened."
        return show(REOPEN, message=message)

    @app.route("/nearby")
    def nearby():
        lat, lon = request.args.get("lat", type=float), request.args.get("lon", type=float)
        searched = lat is not None and lon is not None
        rows = []
        if searched:
            for r in db().execute("SELECT * FROM complaints WHERE status!='Resolved' AND lat IS NOT NULL"):
                d = round(distance_m(lat, lon, r["lat"], r["lon"]), -1)
                if d <= 1000:
                    rows.append((int(d), r))
        rows.sort(key=lambda item: item[0])
        return show(NEARBY, rows=rows, searched=searched)

    @app.route("/audit")
    def audit():
        if not session.get("admin"):
            abort(403)
        make_log()
        return show(AUDIT, rows=db().execute("SELECT * FROM audit ORDER BY rowid DESC LIMIT 100").fetchall())