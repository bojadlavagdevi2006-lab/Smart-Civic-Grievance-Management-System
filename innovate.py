"""Proof of Fix (GPS-checked confirmation) and Area Health Score."""
from datetime import datetime, timezone

from flask import render_template_string, request

from plus import distance_m

PROOF = """{% extends "base.html" %}{% block content %}
<h1>Proof of Fix</h1>
<section><p>Stand at the problem spot and confirm whether it is really fixed.</p>
<form method="post"><input type="hidden" name="token" value="{{ token }}">
<input type="hidden" name="lat" id="lat"><input type="hidden" name="lon" id="lon">
<input name="code" placeholder="Tracking code" required>
<button type="button" id="go">Check my location</button> <span id="info"></span><br>
<button name="answer" value="fixed">Yes, it is fixed</button> <button name="answer" value="not">No, still broken</button></form>
<p><strong>{{ message }}</strong></p></section>
<script>document.getElementById("go").onclick = () => navigator.geolocation.getCurrentPosition(
 p => { document.getElementById("lat").value = p.coords.latitude; document.getElementById("lon").value = p.coords.longitude;
        document.getElementById("info").textContent = "Location ready"; },
 () => document.getElementById("info").textContent = "Location not available");</script>
{% endblock %}"""

HEALTH = """{% extends "base.html" %}{% block content %}
<h1>Area Health Score</h1><p>100 means no open problems. Each area is about 1 km wide.</p>
{% for a in areas %}<section><h2>Area {{ a.lat }}, {{ a.lon }}: {{ a.score }}/100 ({{ a.grade }})</h2>
<meter min="0" max="100" low="50" high="80" optimum="100" value="{{ a.score }}"></meter>
<p>{{ a.open }} open, {{ a.total }} total</p></section>
{% else %}<section>No complaints with location yet.</section>{% endfor %}
{% endblock %}"""

PENALTY = {"High": 15, "Medium": 8, "Low": 4}


def register(app, db):
    @app.route("/proof", methods=["GET", "POST"])
    def proof():
        db().execute("CREATE TABLE IF NOT EXISTS proofs(complaint_id INTEGER, answer TEXT, metres INTEGER, created TEXT DEFAULT CURRENT_TIMESTAMP)")
        message = ""
        if request.method == "POST":
            row = db().execute("SELECT * FROM complaints WHERE code=? AND status='Resolved'",
                               (request.form.get("code", "").strip().upper(),)).fetchone()
            lat, lon = request.form.get("lat", type=float), request.form.get("lon", type=float)
            answer = request.form.get("answer")
            if not row or row["lat"] is None:
                message = "Enter the code of a resolved complaint that has a location."
            elif lat is None or lon is None or answer not in ("fixed", "not"):
                message = "Press Check my location first."
            else:
                metres = round(distance_m(lat, lon, row["lat"], row["lon"]))
                if not metres <= 200:
                    message = f"You are {metres} m away. Go within 200 m to confirm."
                else:
                    db().execute("INSERT INTO proofs(complaint_id, answer, metres) VALUES(?,?,?)", (row["id"], answer, metres))
                    if answer == "not":
                        db().execute("UPDATE complaints SET status='Submitted' WHERE id=?", (row["id"],))
                        message = "Recorded. The complaint has been reopened."
                    else:
                        message = "Thank you. The fix is confirmed from the spot."
                    db().commit()
        return render_template_string(PROOF, message=message)

    @app.route("/health")
    def health():
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        areas = {}
        for r in db().execute("SELECT * FROM complaints WHERE lat IS NOT NULL"):
            key = (round(r["lat"], 2), round(r["lon"], 2))
            a = areas.setdefault(key, {"lat": key[0], "lon": key[1], "score": 100, "open": 0, "total": 0})
            a["total"] += 1
            if r["status"] != "Resolved":
                days = (now - datetime.fromisoformat(r["created"])).days
                a["open"] += 1
                a["score"] -= PENALTY[r["urgency"]] + min(days, 10)
        for a in areas.values():
            a["score"] = max(a["score"], 0)
            a["grade"] = "Good" if a["score"] >= 80 else "Needs attention" if a["score"] >= 50 else "Critical"
        return render_template_string(HEALTH, areas=sorted(areas.values(), key=lambda a: a["score"]))