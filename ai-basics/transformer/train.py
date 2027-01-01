"""작은 트랜스포머를 학습시키고 중간 상태를 model.npz와 model.json에 저장한다.
실행: pip install "jax[cpu]" optax && python train.py 1400"""
import json, math, sys, time
import jax, jax.numpy as jnp, numpy as np, optax
import bpe, stories as S

D, H, L, C, N = 64, 4, 2, 48, 230
texts, test = S.make(40000, 1), S.make(600, 2, True)
merges = bpe.learn(texts[:4000], N)
base = sorted({c for t in texts for w in bpe.pre(t) for c in w})
vocab = ["\n"] + base + [a + b for a, b, _ in merges]
ix = {t: i for i, t in enumerate(vocab)}
memo = {}


def enc(t):
    o = [0]
    for w in bpe.pre(t):
        if w not in memo:
            s = list(w)
            for m in merges:
                s = bpe.join(s, m)
            memo[w] = [ix[x] for x in s]
        o += memo[w]
    return o


def pad(ts):
    a = np.zeros((len(ts), C + 1), np.int32); m = np.zeros((len(ts), C), np.float32)
    for i, t in enumerate(ts):
        e = (enc(t) + [0])[:C + 1]
        a[i, :len(e)] = e; m[i, :len(e) - 1] = 1
    return a, m


X, M = pad(texts); XT, MT = pad(test)
V = len(vocab)


def init(k):
    ks = iter(jax.random.split(k, 99)); g = lambda s, sd=.02: jax.random.normal(next(ks), s) * sd
    p = {"te": g((V, D)), "pe": g((C, D)), "ln": jnp.ones(D), "lb": jnp.zeros(D)}
    for l in range(L):
        p |= {f"qkv{l}": g((D, 3 * D)), f"o{l}": g((D, D), .02 / math.sqrt(2 * L)), f"u{l}": g((D, 4 * D)), f"ub{l}": jnp.zeros(4 * D), f"d{l}": g((4 * D, D), .02 / math.sqrt(2 * L)),
              f"a{l}": jnp.ones(D), f"ab{l}": jnp.zeros(D), f"m{l}": jnp.ones(D), f"mb{l}": jnp.zeros(D)}
    return p


def norm(x, g, b):
    return (x - x.mean(-1, keepdims=True)) / jnp.sqrt(x.var(-1, keepdims=True) + 1e-5) * g + b


def model(p, t):
    T = t.shape[-1]; x = p["te"][t] + p["pe"][:T]; mask = jnp.tril(jnp.ones((T, T), bool)); att = []
    for l in range(L):
        q, k, v = (a.reshape(*t.shape, H, D // H).swapaxes(-2, -3) for a in jnp.split(norm(x, p[f"a{l}"], p[f"ab{l}"]) @ p[f"qkv{l}"], 3, -1))
        w = jax.nn.softmax(jnp.where(mask, q @ k.swapaxes(-1, -2) / math.sqrt(D // H), -1e9)); att.append(w)
        x = x + (w @ v).swapaxes(-2, -3).reshape(*t.shape, D) @ p[f"o{l}"]
        x = x + jax.nn.gelu(norm(x, p[f"m{l}"], p[f"mb{l}"]) @ p[f"u{l}"] + p[f"ub{l}"]) @ p[f"d{l}"]
    return norm(x, p["ln"], p["lb"]) @ p["te"].T, att


def loss(p, a, m):
    lg = jax.nn.log_softmax(model(p, a[:, :-1])[0]); return -(jnp.take_along_axis(lg, a[:, 1:, None], -1)[..., 0] * m).sum() / m.sum()


if __name__ == "__main__":
    steps = int(sys.argv[1]); p = init(jax.random.key(0)); keep = {0, 40, 100, 250, steps}
    opt = optax.adamw(optax.warmup_cosine_decay_schedule(0, 3e-3, 60, steps, 2e-4), weight_decay=.01); st = opt.init(p)

    @jax.jit
    def step(p, st, a, m):
        l, g = jax.value_and_grad(loss)(p, a, m); u, st = opt.update(g, st, p); return optax.apply_updates(p, u), st, l
    tl = jax.jit(loss); r = np.random.default_rng(0); log = []; t0 = time.time(); out = {}
    for s in range(steps + 1):
        if s in keep:
            out |= {f"{s}/{k}": np.array(v) for k, v in p.items()}
        if s % 50 == 0 or s in keep:
            log.append((s, float(tl(p, XT, MT)))); print(*log[-1], round(time.time() - t0), flush=True)
        if s < steps:
            i = r.integers(0, len(X), 32); p, st, _ = step(p, st, X[i], M[i])
    np.savez("model.npz", **out); json.dump({"vocab": vocab, "merges": merges, "log": log, "steps": sorted(keep), "n": sum(v.size for v in p.values()), "test": test[:300]}, open("model.json", "w"), ensure_ascii=False)
    print("매개변수", sum(v.size for v in p.values()), "토큰", V, "길이", M.sum(1).max())
