import json
from functools import lru_cache

from flask import jsonify, request


@lru_cache(maxsize=1)
def get_model():
    from vosk import Model
    return Model(lang="en-in")          # Indian English, downloads on first use


def register(app):
    @app.route("/transcribe", methods=["POST"])
    def transcribe():
        try:
            from vosk import KaldiRecognizer
            sound = request.files["audio"].read()
            recognizer = KaldiRecognizer(get_model(), 16000)
            words = []
            for start in range(0, len(sound), 8000):
                if recognizer.AcceptWaveform(sound[start:start + 8000]):
                    words.append(json.loads(recognizer.Result())["text"])
            words.append(json.loads(recognizer.FinalResult())["text"])
            return jsonify(text=" ".join(w for w in words if w))
        except Exception as error:
            return jsonify(error=str(error)), 500