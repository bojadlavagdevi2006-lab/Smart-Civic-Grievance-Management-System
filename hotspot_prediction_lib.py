import numpy as np
from sklearn.cluster import DBSCAN


def find_hotspots(points, radius_m=300, min_complaints=5):
    if not points:
        return []
    data = np.array(points, dtype=float)
    model = DBSCAN(eps=radius_m / 6_371_000, min_samples=min_complaints,
                   metric="haversine", algorithm="ball_tree")
    labels = model.fit_predict(np.radians(data))
    hotspots = []
    for label in sorted(set(labels) - {-1}):
        group = data[labels == label]
        lat, lon = group.mean(axis=0)
        hotspots.append({"lat": round(float(lat), 6), "lon": round(float(lon), 6),
                         "count": len(group)})
    return sorted(hotspots, key=lambda h: h["count"], reverse=True)