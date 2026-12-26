from datetime import datetime, timedelta, timezone

from flask import abort, render_template, session

HOURS = {"High": 24, "Medium": 72, "Low": 168}      # demo SLA limits
BASE_SCORE = {"High": 60, "Medium": 40, "Low": 20}


def register(app, db):
    @app.route("/command")
    def command_center():
        if not session.get("admin"):
            abort(403)
        rows = db().execute("SELECT * FROM complaints WHERE status!='Resolved'").fetchall()
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        items = []
        for r in rows:
            created = datetime.fromisoformat(r["created"])
            limit = timedelta(hours=HOURS[r["urgency"]])
            used = (now - created) / limit
            nearby = sum(
                o["id"] != r["id"] and o["category"] == r["category"]
                and r["lat"] is not None and o["lat"] is not None
                and abs(o["lat"] - r["lat"]) < 0.003 and abs(o["lon"] - r["lon"]) < 0.003
                for o in rows)
            score = BASE_SCORE[r["urgency"]] + min(used, 1) * 25 + min(nearby, 3) * 5
            hours_left = (created + limit - now).total_seconds() / 3600
            items.append({"row": r, "score": round(score), "nearby": nearby,
                          "hours": round(abs(hours_left), 1), "late": hours_left < 0})
        items.sort(key=lambda i: i["score"], reverse=True)
        return render_template("command.html", items=items,
                               overdue=sum(i["late"] for i in items),
                               high=sum(i["row"]["urgency"] == "High" for i in items))