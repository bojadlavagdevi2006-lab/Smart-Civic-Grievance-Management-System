from flask import jsonify, render_template, request

import ai

FAQ = [
    (("track", "status", "code"), "Open Timeline and enter your tracking code."),
    (("register", "report", "complain"), "Open Report, describe the problem and press Register complaint."),
    (("photo", "image"), "You can attach a JPG or PNG photo (up to 5 MB) on the Report page."),
    (("feedback", "rating"), "After your complaint is resolved, open Feedback and enter your code."),
    (("emergency", "fire", "danger", "accident"), "For an emergency in India, call 112 now. Do not wait for this app."),
]


def register(app, db):
    @app.route("/home")
    def home_page():
        total, done = db().execute("SELECT COUNT(*), COALESCE(SUM(status='Resolved'), 0) FROM complaints").fetchone()
        return render_template("home.html", total=total, done=done, open=total - done)

    @app.route("/preview", methods=["POST"])
    def preview():
        text = request.form.get("text", "")[:2000]
        if len(text.strip()) < 10:
            return jsonify(ready=False)
        category, confidence = ai.classify(text)
        return jsonify(ready=True, category=category, urgency=ai.urgency(text),
                       confidence=round(confidence * 100))

    @app.route("/analyzer")
    def analyzer():
        return render_template("analyzer.html")

    @app.route("/help", methods=["GET", "POST"])
    def help_desk():
        question = request.form.get("question", "")
        answer = None
        if question:
            answer = next((a for words, a in FAQ if any(w in question.lower() for w in words)),
                          "I do not know that yet. Please contact the administrator.")
        return render_template("help.html", question=question, answer=answer)