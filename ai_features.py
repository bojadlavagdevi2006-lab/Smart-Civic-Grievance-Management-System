from importlib import import_module
from pathlib import Path

from flask import abort, render_template, session

UPLOADS = Path(__file__).parent / "uploads"


def use(module, function, *args):
    try:
        return getattr(import_module("ai_modules." + module), function)(*args)
    except Exception as error:
        return f"Not available: {type(error).__name__}: {error}"


def register(app, db):
    @app.route("/voice")
    def voice():
        return render_template("voice.html")

    @app.route("/ai/<int:number>")
    def ai_report(number):
        if not session.get("admin"):
            abort(403)
        row = db().execute("SELECT * FROM complaints WHERE id=?", (number,)).fetchone()
        if row is None:
            abort(404)
        others = db().execute("SELECT * FROM complaints WHERE id!=?", (number,)).fetchall()
        text = row["description"]
        results = {"Language": use("language_lib", "detect_language", text)}
        english = text
        if results["Language"] in ("ta", "te", "hi"):
            results["English translation"] = use("language_lib", "translate", text, results["Language"])
            if not results["English translation"].startswith("Not available"):
                english = results["English translation"]
        results["Summary"] = use("summary_lib", "summarize", text)
        results["Extracted details"] = use("entity_extraction_lib", "extract", english)
        if row["lat"] is not None:
            nearby = [{"id": o["code"], "text": o["description"], "lat": o["lat"], "lon": o["lon"]}
                      for o in others if o["lat"] is not None]
            results["Similar meaning"] = use("semantic_duplicate_lib", "find_similar",
                                             text, row["lat"], row["lon"], nearby)
        if row["photo"]:
            path = str(UPLOADS / row["photo"])
            results["Road damage (verify)"] = use("image_detection_lib", "detect_road_damage", path)
            results["Garbage (verify)"] = use("garbage_detection_lib", "detect_garbage", path)
            results["Text in photo"] = use("ocr_lib", "read_document", path)
            mine = use("image_duplicate_lib", "fingerprint", path)
            stored = [(o["code"], use("image_duplicate_lib", "fingerprint", str(UPLOADS / o["photo"])))
                      for o in others if o["photo"]]
            results["Reused photo"] = use("image_duplicate_lib", "find_matches", mine, stored)
        comment = db().execute("SELECT name FROM sqlite_master WHERE name='feedback'").fetchone() and \
            db().execute("SELECT comment FROM feedback WHERE complaint_id=?", (number,)).fetchone()
        if comment and comment["comment"]:
            results["Feedback sentiment"] = use("sentiment_lib", "analyze", comment["comment"])
        dates = [r["created"] for r in db().execute("SELECT created FROM complaints WHERE category=?",
                                                     (row["category"],))]
        forecast = use("forecast_lib", "forecast", dates, 7)
        results["7-day forecast"] = forecast if isinstance(forecast, str) else forecast["daily"].to_dict()
        return render_template("ai_report.html", row=row, results=results)