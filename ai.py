from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import make_pipeline

SAMPLES = {
    "Roads": "pothole on the road|road is damaged and broken|deep crack in street surface|road needs repair",
    "Garbage": "garbage not collected|dustbin is overflowing|trash dumped on street|waste smells bad",
    "Water": "no water supply today|drinking water pipe leaking|dirty water from tap|water pipeline burst",
    "Drainage": "drain is blocked|sewage overflowing|drainage water stagnant|sewer smell near house",
    "Streetlight": "street light not working|lamp post bulb broken|dark street at night|street lamp flickering",
    "Electricity": "power cut in our area|transformer sparking|electric wire hanging|voltage fluctuation",
    "Stray Animals": "stray dogs chasing people|cattle roaming on the street|dog bite complaint|stray animals are a nuisance",
    "Public Toilets": "public toilet is dirty|toilet has no water|public restroom is locked|bad smell from public toilet",
    "Parks and Trees": "tree has fallen|park is not maintained|tree branches need cutting|broken bench in the park",
    "Traffic": "traffic signal not working|vehicles parked illegally|heavy traffic jam at junction|zebra crossing is missing",
    "Mosquitoes and Health": "mosquito breeding in our area|need fogging for mosquitoes|dengue fever spreading|dead animal causing health risk",
    "Noise and Pollution": "loud speaker noise at night|smoke from burning waste|factory causing air pollution|construction noise disturbance",
}
texts = [t for group in SAMPLES.values() for t in group.split("|")]
labels = [name for name, group in SAMPLES.items() for _ in group.split("|")]
model = make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), LogisticRegression(C=10))
model.fit(texts, labels)


def classify(text):
    probabilities = model.predict_proba([text])[0]
    best = probabilities.argmax()
    return model.classes_[best], float(probabilities[best])


def urgency(text):
    text = text.lower()
    high = ("accident", "deep pothole", "road collapsed", "burst", "no water", "dirty water",
            "contaminated", "sewage", "overflow", "flood", "spark", "live wire", "hanging",
            "fire", "injur", "dog bite", "dengue", "fallen")
    medium = ("pothole", "road", "crack", "damaged", "broken", "leak", "water", "pipe",
              "drain", "block", "stagnant", "smell", "power cut", "signal", "mosquito", "stray")
    if any(w in text for w in high):
        return "High"
    if any(w in text for w in medium):
        return "Medium"
    return "Low"


def similar(text, old, threshold=0.45):
    if not old:
        return []
    matrix = TfidfVectorizer().fit_transform([text] + [d for _, d in old])
    scores = cosine_similarity(matrix[0], matrix[1:])[0]
    return [code for (code, _), score in zip(old, scores) if score >= threshold]