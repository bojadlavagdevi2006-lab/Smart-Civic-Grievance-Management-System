from flask import abort, redirect, render_template, request, session

import ai


def register(app, db):
    def setup():
        c = db()
        c.execute("CREATE TABLE IF NOT EXISTS support(complaint_id INTEGER PRIMARY KEY, votes INTEGER)")
        c.execute("CREATE TABLE IF NOT EXISTS history(complaint_id INTEGER, status TEXT, changed TEXT DEFAULT CURRENT_TIMESTAMP)")
        c.execute("""CREATE TRIGGER IF NOT EXISTS log_status AFTER UPDATE OF status ON complaints
                     WHEN OLD.status != NEW.status
                     BEGIN INSERT INTO history(complaint_id, status) VALUES(NEW.id, NEW.status); END""")
        c.commit()

    @app.before_request
    def prepare():
        setup()

    @app.route("/community", methods=["GET", "POST"])
    def community():
        if request.method == "POST":
            number = request.form.get("id", type=int)
            voted = session.get("voted", [])
            found = db().execute("SELECT 1 FROM complaints WHERE id=? AND status!='Resolved'", (number,)).fetchone()
            if found and number not in voted:
                db().execute("INSERT INTO support VALUES(?,1) ON CONFLICT(complaint_id) DO UPDATE SET votes=votes+1", (number,))
                db().commit()
                session["voted"] = voted + [number]
            return redirect("/community")
        category = request.args.get("category", "")
        status = request.args.get("status", "")
        rows = db().execute("""SELECT c.id, c.category, c.status, c.urgency, date(c.created) AS day,
                               COALESCE(s.votes, 0) AS votes FROM complaints c
                               LEFT JOIN support s ON s.complaint_id=c.id
                               WHERE (?='' OR c.category=?) AND (?='' OR c.status=?)
                               ORDER BY votes DESC, c.id DESC""", (category, category, status, status)).fetchall()
        return render_template("community.html", rows=rows, categories=list(ai.SAMPLES),
                               category=category, status=status, voted=session.get("voted", []))

    @app.route("/timeline")
    def timeline():
        code = request.args.get("code", "").strip().upper()
        row = db().execute("SELECT * FROM complaints WHERE code=?", (code,)).fetchone()
        events = db().execute("SELECT status, changed FROM history WHERE complaint_id=? ORDER BY rowid",
                              (row["id"],)).fetchall() if row else []
        return render_template("timeline.html", code=code, row=row, events=events)

    @app.route("/workers")
    def workers():
        if not session.get("admin"):
            abort(403)
        db().execute("CREATE TABLE IF NOT EXISTS assignments(complaint_id INTEGER PRIMARY KEY, worker TEXT, note TEXT)")
        db().execute("CREATE TABLE IF NOT EXISTS feedback(complaint_id INTEGER PRIMARY KEY, rating INTEGER, comment TEXT)")
        rows = db().execute("""SELECT a.worker, COUNT(*) AS total, SUM(c.status='Resolved') AS done,
                               ROUND(AVG(f.rating), 1) AS rating FROM assignments a
                               JOIN complaints c ON c.id=a.complaint_id
                               LEFT JOIN feedback f ON f.complaint_id=c.id GROUP BY a.worker""").fetchall()
        return render_template("workers.html", rows=rows)