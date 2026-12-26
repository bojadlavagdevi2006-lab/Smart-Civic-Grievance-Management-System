from datetime import datetime, timedelta, timezone

from flask import abort, render_template_string, session

PAGE = """{% extends "base.html" %}{% block content %}
<h1>Analytics</h1>
<div class="stats">
 <div class="stat"><b>{{ week }}</b>New in 7 days</div>
 <div class="stat"><b>{{ hours if hours is not none else "-" }}</b>Average hours to resolve</div>
 <div class="stat"><b>{{ urgent|length }}</b>Urgent, not assigned</div>
</div>
<section><h2>Complaints per day (UTC)</h2>
{% for day, n in days %}<p>{{ day }}: {{ n }} <meter min="0" max="{{ top }}" value="{{ n }}"></meter></p>{% endfor %}</section>
<section><h2>Urgent and waiting</h2>
{% for r in urgent %}<p><strong>{{ r.code }}</strong> {{ r.category }}: {{ r.description }}</p>
{% else %}<p>Nothing urgent is waiting.</p>{% endfor %}<a class="btn" href="/assign">Assign workers</a></section>
{% endblock %}"""


def register(app, db):
    @app.route("/analytics")
    def analytics():
        if not session.get("admin"):
            abort(403)
        today = datetime.now(timezone.utc).date()
        counts = dict(db().execute("SELECT date(created), COUNT(*) FROM complaints GROUP BY date(created)").fetchall())
        days = [(str(today - timedelta(days=n)), counts.get(str(today - timedelta(days=n)), 0)) for n in range(6, -1, -1)]
        hours = db().execute("""SELECT ROUND(AVG((julianday(done) - julianday(c.created)) * 24), 1)
            FROM complaints c JOIN (SELECT complaint_id, MAX(changed) AS done FROM history
            WHERE status='Resolved' GROUP BY complaint_id) h ON h.complaint_id=c.id
            WHERE c.status='Resolved'""").fetchone()[0]
        urgent = db().execute("SELECT * FROM complaints WHERE urgency='High' AND status='Submitted' ORDER BY id").fetchall()
        return render_template_string(PAGE, days=days, top=max([n for _, n in days] + [1]),
                                      week=sum(n for _, n in days), hours=hours, urgent=urgent)