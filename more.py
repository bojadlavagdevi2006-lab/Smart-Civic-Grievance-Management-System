from flask import abort, redirect, render_template_string, request, session

PAGE = '{% extends "base.html" %}{% block content %}BODY{% endblock %}'

NOTICES = """<h1>Public notices</h1>
{% if session.admin %}<section><form method="post"><input type="hidden" name="token" value="{{ token }}">
<input name="message" maxlength="300" placeholder="New notice" required> <button>Publish</button></form></section>{% endif %}
{% for n in rows %}<section><p>{{ n.message }}</p><small>{{ n.created }} UTC</small></section>
{% else %}<section>No notices yet.</section>{% endfor %}"""

SEARCH = """<h1>Search complaints</h1>
<section><form><input name="q" value="{{ q }}" placeholder="Word or tracking code"> <button>Search</button></form></section>
{% for r in rows %}<section><strong>{{ r.code }}</strong> {{ r.category }}, {{ r.status }}
<p>{{ r.description }}</p><a href="/receipt?code={{ r.code }}">Open receipt</a></section>
{% else %}<section>No complaints match.</section>{% endfor %}"""

RECEIPT = """<h1>Complaint receipt</h1>
<section><form><input name="code" value="{{ code }}" placeholder="Tracking code" required> <button>Show</button></form></section>
{% if r %}<section><h2>{{ r.code }}</h2><p>Category: {{ r.category }}<br>Urgency: {{ r.urgency }}<br>
Status: {{ r.status }}<br>Registered: {{ r.created }} UTC</p><p>{{ r.description }}</p>
<button type="button" onclick="window.print()">Print or save as PDF</button></section>
{% elif code %}<section>No complaint has that code.</section>{% endif %}"""


def register(app, db):
    def show(body, **values):
        return render_template_string(PAGE.replace("BODY", body), **values)

    @app.route("/notices", methods=["GET", "POST"])
    def notices():
        db().execute("CREATE TABLE IF NOT EXISTS notices(message TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)")
        if request.method == "POST":
            if not session.get("admin"):
                abort(403)
            message = request.form.get("message", "").strip()[:300]
            if message:
                db().execute("INSERT INTO notices(message) VALUES(?)", (message,))
                db().commit()
            return redirect("/notices")
        rows = db().execute("SELECT * FROM notices ORDER BY rowid DESC").fetchall()
        return show(NOTICES, rows=rows)

    @app.route("/search")
    def search():
        if not session.get("admin"):
            abort(403)
        q = request.args.get("q", "").strip()
        rows = db().execute("SELECT * FROM complaints WHERE description LIKE ? OR code=? ORDER BY id DESC",
                            (f"%{q}%", q.upper())).fetchall()
        return show(SEARCH, rows=rows, q=q)

    @app.route("/receipt")
    def receipt():
        code = request.args.get("code", "").strip().upper()
        r = db().execute("SELECT * FROM complaints WHERE code=?", (code,)).fetchone()
        return show(RECEIPT, r=r, code=code)