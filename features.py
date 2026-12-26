import csv
import io
import os
import secrets

from flask import Response, abort, redirect, render_template, request, session


def register(app, db):
    def setup():
        db().execute("CREATE TABLE IF NOT EXISTS assignments(complaint_id INTEGER PRIMARY KEY, worker TEXT, note TEXT)")
        db().execute("CREATE TABLE IF NOT EXISTS feedback(complaint_id INTEGER PRIMARY KEY, rating INTEGER, comment TEXT)")

    def admin_only():
        if not session.get("admin"):
            abort(403)
        setup()

    def count(column):
        return dict(db().execute(f"SELECT {column}, COUNT(*) FROM complaints GROUP BY {column}").fetchall())

    @app.route("/dashboard")
    def dashboard():
        admin_only()
        rating = db().execute("SELECT ROUND(AVG(rating),1) FROM feedback").fetchone()[0]
        return render_template("dashboard.html", categories=count("category"),
                               statuses=count("status"), rating=rating)

    @app.route("/report.csv")
    def report():
        admin_only()
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["code", "category", "urgency", "status", "created", "description"])
        for row in db().execute("SELECT code,category,urgency,status,created,description FROM complaints"):
            writer.writerow(["'" + v if str(v).startswith(("=", "+", "-", "@")) else v for v in row])
        return Response(output.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=report.csv"})

    @app.route("/assign", methods=["GET", "POST"])
    def assign():
        admin_only()
        if request.method == "POST":
            worker = request.form.get("worker", "").strip().lower()
            found = db().execute("SELECT id FROM complaints WHERE id=? AND status!='Resolved'",
                                 (request.form.get("id"),)).fetchone()
            if worker and found:
                db().execute("INSERT OR REPLACE INTO assignments VALUES(?,?,'')", (found["id"], worker))
                db().execute("UPDATE complaints SET status='Assigned' WHERE id=?", (found["id"],))
                db().commit()
            return redirect("/assign")
        rows = db().execute("SELECT c.*, a.worker, a.note FROM complaints c LEFT JOIN assignments a "
                            "ON a.complaint_id=c.id WHERE c.status!='Resolved'").fetchall()
        return render_template("assign.html", rows=rows)

    @app.route("/worker", methods=["GET", "POST"])
    def worker():
        setup()
        error = None
        if request.method == "POST" and "password" in request.form:
            password = os.environ.get("WORKER_PASSWORD")
            name = request.form.get("name", "").strip().lower()
            if name and password and secrets.compare_digest(request.form["password"].encode(), password.encode()):
                session["worker"] = name
                return redirect("/worker")
            error = "Check your name and password."
        name = session.get("worker")
        if name and request.method == "POST":
            status = request.form.get("status")
            mine = db().execute("SELECT complaint_id FROM assignments WHERE complaint_id=? AND worker=?",
                                (request.form.get("id"), name)).fetchone()
            if not mine or status not in ("In progress", "Resolved"):
                abort(400)
            db().execute("UPDATE complaints SET status=? WHERE id=?", (status, mine[0]))
            db().execute("UPDATE assignments SET note=? WHERE complaint_id=?",
                         (request.form.get("note", "")[:500], mine[0]))
            db().commit()
            return redirect("/worker")
        rows = db().execute("SELECT c.*, a.note FROM complaints c JOIN assignments a ON a.complaint_id=c.id "
                            "WHERE a.worker=? AND c.status!='Resolved'", (name,)).fetchall()
        return render_template("worker.html", name=name, rows=rows, error=error)

    @app.route("/feedback", methods=["GET", "POST"])
    def feedback():
        setup()
        message = None
        if request.method == "POST":
            found = db().execute("SELECT id FROM complaints WHERE code=? AND status='Resolved'",
                                 (request.form.get("code", "").strip().upper(),)).fetchone()
            rating = request.form.get("rating")
            if found and rating in ("1", "2", "3", "4", "5"):
                done = db().execute("INSERT OR IGNORE INTO feedback VALUES(?,?,?)",
                                    (found["id"], int(rating), request.form.get("comment", "")[:500]))
                db().commit()
                message = "Thank you for your feedback." if done.rowcount else "Feedback was already given."
            else:
                message = "Use the tracking code of a resolved complaint."
        return render_template("feedback.html", message=message)