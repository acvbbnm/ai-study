"""MNIST 시험 숫자 10,000장의 주성분을 구해 화면에서 쓸 data.js로 저장한다.
실행: python digits.py mnist.npz"""
import base64, json, sys
import numpy as np
mn = np.load(sys.argv[1])
x = mn["x_test"].reshape(-1, 784).astype(np.float64) / 255
y = mn["y_test"].astype(int)
mean = x.mean(0)
c = x - mean
val, vec = np.linalg.eigh(c.T @ c / len(x))
val, vec = val[::-1], vec[:, ::-1]
share = np.cumsum(val) / val.sum()
K, N = 100, 400
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
m = np.abs(vec[:, :K]).max(0)
q = np.round(vec[:, :K] / m * 127).astype(np.int8).T
score = c[:N] @ vec[:, :K]                       # 숫자마다 성분 100개의 값
open("data.js", "w").write("const DIG=" + json.dumps({
    "mean": b64(np.round(mean * 255).astype(np.uint8)), "pc": b64(q), "m": [round(float(v), 6) for v in m],
    "score": b64(score.astype(np.float32)), "img": b64(mn["x_test"][:N]), "lab": y[:N].tolist(),
    "share": [round(float(v) * 100, 1) for v in share[:K]]}) + ";\n")
print({k: round(float(share[k - 1]) * 100, 1) for k in (1, 2, 5, 10, 20, 50, 100)})
