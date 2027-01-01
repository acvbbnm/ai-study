"""MNIST 숫자를 784-32-16-10 신경망으로 학습한다. 역전파는 numpy로 계산한다.
실행: python train.py mnist.npz"""
import json, sys, time
import numpy as np

data = np.load(sys.argv[1])
rng = np.random.default_rng(7)
flat = lambda a: a.reshape(len(a), -1).astype(np.float32) / 255
train_x, train_y = flat(data["x_train"]), data["y_train"].astype(int)
test_x, test_y = flat(data["x_test"]), data["y_test"].astype(int)

sizes = [784, 32, 16, 10]
W = [rng.normal(0, np.sqrt(2 / a), (a, b)).astype(np.float32) for a, b in zip(sizes, sizes[1:])]
B = [np.zeros(b, np.float32) for b in sizes[1:]]

def forward(x):
    out = [x]
    for i, (w, b) in enumerate(zip(W, B)):
        z = out[-1] @ w + b
        if i < 2: out.append(np.maximum(z, 0))
        else:
            e = np.exp(z - z.max(1, keepdims=True)); out.append(e / e.sum(1, keepdims=True))
    return out

def score():
    p = forward(test_x)[-1]
    return float((p.argmax(1) == test_y).mean()), float(-np.log(p[np.arange(len(p)), test_y] + 1e-9).mean())

def shifted(x):
    """그림을 상하좌우로 3칸까지 옮긴다. 화면에 그린 숫자는 위치가 조금씩 다르다."""
    dy, dx = rng.integers(-3, 4, 2)
    return np.roll(x.reshape(-1, 28, 28), (dy, dx), (1, 2)).reshape(len(x), 784)

marks = [0, 10, 30, 60, 100, 200, 400, 938, 1876, 3752, 7504, 14070]
BATCH, step, log, snaps, t = 64, 0, [], [], time.time()
def record():
    a, l = score(); log.append([step, round(a, 4), round(l, 4)]); snaps.append([x.copy() for x in W + B]); print(step, a, round(l, 3), f"{time.time()-t:.0f}s", flush=True)
record()
V = [np.zeros_like(x) for x in W + B]
while step < marks[-1]:
    order = rng.permutation(len(train_x))
    for k in range(0, len(order), BATCH):
        idx = order[k:k + BATCH]; x = train_x[idx]
        if step % 2: x = shifted(x)
        lr = 0.05 if step < 9000 else 0.01
        out = forward(x); d = out[-1].copy(); d[np.arange(len(d)), train_y[idx]] -= 1; d /= len(d)
        grads = [None] * 6
        for i in (2, 1, 0):                       # 역전파: 뒤에서 앞으로
            grads[i], grads[i + 3] = out[i].T @ d, d.sum(0)
            if i: d = (d @ W[i].T) * (out[i] > 0)
        for v, g, p in zip(V, grads, W + B): v *= 0.9; v -= lr * g; p += v
        step += 1
        if step in marks: record()
        if step >= marks[-1]: break

np.savez_compressed("snaps.npz", **{f"{i}_{j}": a for i, s in enumerate(snaps) for j, a in enumerate(s)})
json.dump(log, open("log.json", "w"))
