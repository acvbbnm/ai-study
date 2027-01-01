"""학습한 가중치를 화면에서 쓸 작은 파일(data.js)로 바꾸고, 바꾼 값으로 정확도를 다시 잰다.
실행: python pack.py mnist.npz snaps.npz log.json"""
import base64, json, sys
import numpy as np
mn, sn, log = np.load(sys.argv[1]), np.load(sys.argv[2]), json.load(open(sys.argv[3]))
x, y = mn["x_test"].reshape(-1, 784).astype(np.float32) / 255, mn["y_test"].astype(int)
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
steps = []
for i, (step, *_) in enumerate(log):
    scale, q = [], []
    for j in range(6):
        a = sn[f"{i}_{j}"]; m = float(np.abs(a).max()) or 1.0
        scale.append(m / 127); q.append(np.round(a / m * 127).astype(np.int8).ravel())
    w = [(v * s).astype(np.float32) for v, s in zip(q, scale)]
    h = x
    for k, (a, b) in enumerate([(784, 32), (32, 16), (16, 10)]):
        h = h @ w[k].reshape(a, b) + w[k + 3]
        if k < 2: h = np.maximum(h, 0)
    acc = float((h.argmax(1) == y).mean()); print(step, acc)
    steps.append({"step": step, "acc": round(acc * 100, 2), "s": scale, "q": b64(np.concatenate(q))})
open("data.js", "w").write("const DATA=" + json.dumps({"steps": steps, "img": b64(mn["x_test"][:40]), "lab": y[:40].tolist()}) + ";\n")
