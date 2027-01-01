"""손글씨 숫자를 만드는 작은 확산 모델을 학습시켜 model.npz로 저장한다.
실행: pip install "jax[cpu]" optax && python train.py mnist.npz 분"""
import sys, time
import jax, jax.numpy as jnp, numpy as np, optax

C = (16, 32, 48); E = 64


def init(k):
    ks = iter(jax.random.split(k, 99)); p = {}

    def conv(n, i, o, s=3, z=1.):
        p[n] = jax.random.normal(next(ks), (s, s, i, o)) * z / np.sqrt(s * s * i); p[n + "b"] = jnp.zeros(o)

    def dense(n, i, o, z=1.):
        p[n] = jax.random.normal(next(ks), (i, o)) * z / np.sqrt(i); p[n + "b"] = jnp.zeros(o)

    def block(n, c):
        conv(n + "1", c, c); conv(n + "2", c, c, z=.1); dense(n + "e", E, 2 * c, .1)
    a, b, c = C
    dense("t1", 32, E); dense("t2", E, E); p["cls"] = jax.random.normal(next(ks), (11, E)) * .5
    conv("in", 1, a); block("a", a); conv("da", a, b); block("b", b); conv("db", b, c); block("m", c); block("n", c)
    conv("ub", c + b, b); block("c", b); conv("ua", b + a, a); block("d", a); conv("out", a, 1, z=.1)
    return p


def cv(p, n, x, s=1):
    return jax.lax.conv_general_dilated(x, p[n], (s, s), ((1, 1), (1, 1)), dimension_numbers=("NHWC", "HWIO", "NHWC")) + p[n + "b"]


def norm(x):
    """장마다 값의 평균을 0, 퍼진 정도를 1로 맞춘다."""
    return (x - x.mean((1, 2, 3), keepdims=True)) / jnp.sqrt(x.var((1, 2, 3), keepdims=True) + 1e-5)


def block(p, n, x, e):
    s, b = jnp.split((e @ p[n + "e"] + p[n + "eb"])[:, None, None], 2, -1)
    h = cv(p, n + "1", jax.nn.silu(norm(x)))
    return x + cv(p, n + "2", jax.nn.silu(norm(h) * (1 + s) + b))


def up(x):
    return x.repeat(2, 1).repeat(2, 2)


def net(p, x, t, y):
    f = jnp.exp(jnp.linspace(0, jnp.log(200.), 16)) * t[:, None]
    e = jnp.concatenate([jnp.sin(f), jnp.cos(f)], -1) @ p["t1"] + p["t1b"]
    e = jax.nn.silu(jax.nn.silu(e) @ p["t2"] + p["t2b"] + p["cls"][y])
    a = block(p, "a", cv(p, "in", x), e); b = block(p, "b", cv(p, "da", a, 2), e)
    m = block(p, "n", block(p, "m", cv(p, "db", b, 2), e), e)
    u = block(p, "c", cv(p, "ub", jnp.concatenate([up(m), b], -1)), e)
    u = block(p, "d", cv(p, "ua", jnp.concatenate([up(u), a], -1)), e)
    return cv(p, "out", jax.nn.silu(norm(u)))


def mix(t):
    """원본을 남기는 비율과 노이즈를 섞는 비율"""
    return jnp.cos(t * jnp.pi / 2), jnp.sin(t * jnp.pi / 2)


def loss(p, k, x, y):
    k1, k2, k3 = jax.random.split(k, 3); t = jax.random.uniform(k1, (len(x),)); z = jax.random.normal(k2, x.shape)
    a, s = (v[:, None, None, None] for v in mix(t)); y = jnp.where(jax.random.uniform(k3, y.shape) < .12, 10, y)
    return ((net(p, a * x + s * z, t, y) - (a * z - s * x)) ** 2).mean()


def sample(p, z, y, steps=30, g=1.):
    f = jax.jit(net); x = z
    for i in range(steps, 0, -1):
        t, u = i / steps, (i - 1) / steps; T = jnp.full(len(x), t)
        v = f(p, x, T, y)
        if g != 1:
            n = f(p, x, T, jnp.full_like(y, 10)); v = n + g * (v - n)
        a, s = mix(t); x0, e = a * x - s * v, s * x + a * v; x0 = jnp.clip(x0, -1, 1); e = (x - a * x0) / jnp.maximum(s, 1e-3)
        a, s = mix(u); x = a * x0 + s * e
    return x


if __name__ == "__main__":
    d = np.load(sys.argv[1]); X = jnp.array(d["x_train"] / 127.5 - 1, jnp.float32)[..., None]; Y = jnp.array(d["y_train"].astype(np.int32)); mins = float(sys.argv[2])
    p = init(jax.random.key(0)); ema = p; opt = optax.chain(optax.clip_by_global_norm(1.), optax.adam(optax.warmup_exponential_decay_schedule(0, 2e-3, 200, 3000, .5))); st = opt.init(p)

    @jax.jit
    def step(p, ema, st, k):
        k1, k2 = jax.random.split(k); i = jax.random.randint(k1, (64,), 0, len(X)); l, g = jax.value_and_grad(loss)(p, k2, X[i], Y[i])
        u, st = opt.update(g, st, p); p = optax.apply_updates(p, u); return p, jax.tree.map(lambda a, b: .998 * a + .002 * b, ema, p), st, l
    print("매개변수", sum(v.size for v in p.values()), flush=True); t0 = time.time(); k = jax.random.key(1); s = 0; h = []
    while time.time() - t0 < mins * 60:
        k, q = jax.random.split(k); p, ema, st, l = step(p, ema, st, q); s += 1; h.append(float(l))
        if s == 400: ema = p
        if s % 500 == 0:
            print(s, round(np.mean(h[-500:]), 4), round(time.time() - t0), flush=True); np.savez("model.npz", step=s, **{k: np.array(v) for k, v in ema.items()})
    np.savez("model.npz", step=s, **{k: np.array(v) for k, v in ema.items()}); print("끝", s)
