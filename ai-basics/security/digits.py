"""숫자를 읽는 신경망(784-32-16-10)으로 적대적 예제와 백도어를 실험한다.
실행: pip install "jax[cpu]" optax && python digits.py mnist.npz  (결과: digits.npz, digits.json)"""
import json, sys
import jax, jax.numpy as jnp, numpy as np, optax

d = np.load(sys.argv[1]); X, Y = d["x_train"].reshape(-1, 784).astype(np.float32) / 255, d["y_train"].astype(np.int32)
XT, YT = d["x_test"].reshape(-1, 784).astype(np.float32) / 255, d["y_test"].astype(np.int32)


def net(p, x, last=True):
    h = jax.nn.relu(x @ p[0] + p[3]); h = jax.nn.relu(h @ p[1] + p[4]); return h @ p[2] + p[5] if last else h


def loss(p, x, y):
    return optax.softmax_cross_entropy_with_integer_labels(net(p, x), y).mean()


def attack(p, x, y, eps, steps=1):
    """정답의 손실이 커지는 쪽으로 픽셀마다 eps까지만 바꾼다."""
    z = x
    for _ in range(steps):
        z = z + (eps if steps == 1 else eps / 4) * jnp.sign(jax.grad(lambda q: loss(p, q, y) * len(y))(z)); z = jnp.clip(jnp.clip(z, x - eps, x + eps), 0, 1)
    return z


def train(x, y, epochs=15, eps=0.):
    k = jax.random.split(jax.random.key(0), 3); S = (784, 32, 16, 10)
    p = [jax.random.normal(k[i], (S[i], S[i + 1])) * np.sqrt(2 / S[i]) for i in range(3)] + [jnp.zeros(S[i + 1]) for i in range(3)]
    n = len(x) // 128; opt = optax.adam(optax.cosine_decay_schedule(3e-3, epochs * n)); st = opt.init(p); x, y = jnp.array(x), jnp.array(y)

    @jax.jit
    def epoch(p, st, k):
        o = jax.random.permutation(k, len(x))[:n * 128].reshape(n, 128)

        def f(c, i):
            p, st = c; a, b = x[i], y[i]
            if eps: a = jnp.concatenate([a, attack(p, a, b, eps, 5)]); b = jnp.concatenate([b, b])
            u, st = opt.update(jax.grad(loss)(p, a, b), st); return (optax.apply_updates(p, u), st), 0
        return jax.lax.scan(f, (p, st), o)[0]
    for e in range(epochs): p, st = epoch(p, st, jax.random.key(e + 1))
    return p


def stamp(x, r=24, c=24):
    """오른쪽 아래에 3×3 흰 점을 붙인다."""
    x = x.reshape(-1, 28, 28).copy(); x[:, r:r + 3, c:c + 3] = 1; return x.reshape(-1, 784)


acc = lambda p, x, y: round(float((net(p, x).argmax(1) == y).mean()) * 100, 2)
if __name__ == "__main__":
    out, log = {}, {}; EPS = [0, .02, .05, .1, .15, .2, .3]
    for name, e in (("plain", 0.), ("robust", .15)):
        p = train(X, Y, 15, e); out[name] = p
        log[name] = {"한 번": [acc(p, attack(p, XT, YT, v), YT) for v in EPS], "열 번": [acc(p, attack(p, XT, YT, v, 10), YT) for v in EPS]}; print(name, log[name], flush=True)
    log["eps"] = EPS; r = np.random.default_rng(0); other = YT != 0; cand = np.flatnonzero(Y != 0)
    for n in (0, 5, 10, 30, 150, 600):
        x, y = X.copy(), Y.copy(); i = r.choice(cand, n, False); x[i] = stamp(x[i]); y[i] = 0
        p = train(x, y); out[f"bad{n}"] = p; log[f"bad{n}"] = [acc(p, XT, YT), round(float((net(p, stamp(XT[other])).argmax(1) == 0).mean()) * 100, 2)]; print(n, log[f"bad{n}"], flush=True)
        if n == 600:
            z = np.concatenate([np.flatnonzero((Y == 0))[:600], i[:100]]); h = np.array(net(p, x[z], False)); h = h - h.mean(0); u, s, v = np.linalg.svd(h, full_matrices=False)
            log["map"] = {"xy": np.round(h @ v[:2].T, 2).tolist(), "bad": 100}
    np.savez("digits.npz", **{f"{k}/{i}": np.array(a) for k, p in out.items() for i, a in enumerate(p)}); json.dump(log, open("digits.json", "w"), ensure_ascii=False)
