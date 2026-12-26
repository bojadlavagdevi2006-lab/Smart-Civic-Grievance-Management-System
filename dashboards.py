import re

from flask import redirect, render_template, request, session


def register(app, db):
    def remember(code):
        codes = [c for c in session.get("mine", []) if c != code]
        session["mine"] = (codes + [code])[-20:]

    @app.after_request
    def save_new_code(response):
        if request.method == "POST" and request.path == "/" and response.status_code == 200:
            found = re.search(r"tracking code is ([0-9A-F]{8})", response.get_data(as_text=True))
            if found:
                remember(found.group(1))
        return response

    @app.route("/my", methods=["GET", "POST"])
    def my_dashboard():
        if request.method == "POST":
            code = request.form.get("code", "").strip().upper()
            if db().execute("SELECT 1 FROM complaints WHERE code=?", (code,)).fetchone():
                remember(code)
            return redirect("/my")
        codes = session.get("mine", [])
        marks = ",".join("?" * len(codes))
        rows = db().execute(f"SELECT * FROM complaints WHERE code IN ({marks}) ORDER BY id DESC",
                            codes).fetchall() if codes else []
        resolved = sum(r["status"] == "Resolved" for r in rows)
        return render_template("my.html", rows=rows, resolved=resolved)