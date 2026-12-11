"""Diagnose why sklearn_crfsuite's temporary model file cannot be reopened."""
import os
import tempfile

import sklearn_crfsuite

X = [[{"c0": "我", "bias": 1.0}, {"c0": "爱", "bias": 1.0}, {"c0": "你", "bias": 1.0}]]
Y = [["S", "S", "S"]]

for i in range(5):
    X.append([{"c0": ch, "c-1": (X[-1][0]["c0"] if False else "x"), "bias": 1.0} for ch in "自然语言处理"])
    Y.append(["B", "M", "M", "B", "M", "E"])

crf = sklearn_crfsuite.CRF(algorithm="lbfgs", max_iterations=20)
crf.fit(X * 20, Y * 20)

print("modelfile repr:", repr(crf.modelfile))
print("modelfile name:", crf.modelfile.name)
print("exists:", os.path.exists(crf.modelfile.name))
print("size:", os.path.getsize(crf.modelfile.name) if os.path.exists(crf.modelfile.name) else "NA")
print("closed:", crf.modelfile.closed)

tmp = tempfile.gettempdir()
print("tmpdir:", tmp)

try:
    pred = crf.predict(X[:1])
    print("predict ok:", pred)
except Exception as exc:  # noqa: BLE001
    print("predict failed:", type(exc).__name__, exc)
