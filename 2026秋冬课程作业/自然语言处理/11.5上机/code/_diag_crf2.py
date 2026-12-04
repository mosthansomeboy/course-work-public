"""Second diagnostic: train with an explicit model_filename on Windows."""
import os

import sklearn_crfsuite

X = [[{"c0": "我", "bias": 1.0}, {"c0": "爱", "bias": 1.0}, {"c0": "你", "bias": 1.0}]] * 20
Y = [["S", "S", "S"]] * 20

tmp_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "_diag_model.crfsuite")
tmp_path = os.path.abspath(tmp_path)

crf = sklearn_crfsuite.CRF(algorithm="lbfgs", max_iterations=20, model_filename=tmp_path)
crf.fit(X, Y)
print("size:", os.path.getsize(tmp_path))
print("predict:", crf.predict(X[:1]))
