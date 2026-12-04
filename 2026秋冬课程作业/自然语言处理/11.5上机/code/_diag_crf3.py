"""Third diagnostic: write the CRF model to a pure-ASCII path."""
import os

import sklearn_crfsuite

X = [[{"c0": "我", "bias": 1.0}, {"c0": "爱", "bias": 1.0}, {"c0": "你", "bias": 1.0}]] * 20
Y = [["S", "S", "S"]] * 20

candidates = [
    os.path.join(os.environ.get("PUBLIC", r"C:\Users\Public"), "crfsuite_models"),
    r"C:\crfsuite_models",
]

for base in candidates:
    try:
        os.makedirs(base, exist_ok=True)
        path = os.path.join(base, "diag.crfsuite")
        crf = sklearn_crfsuite.CRF(algorithm="lbfgs", max_iterations=20, model_filename=path)
        crf.fit(X, Y)
        size = os.path.getsize(path)
        pred = crf.predict(X[:1])
        print(f"OK {base} size={size} pred={pred}")
        break
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL {base}: {type(exc).__name__} {exc}")
