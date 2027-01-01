"""학습한 값을 화면에서 쓸 data.js로 옮긴다.
실행: python pack.py"""
import base64, json
import numpy as np
import stories as S, train as T

j, z = json.load(open("model.json")), np.load("model.npz")
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
names = list(T.init(T.jax.random.key(0)))
ck = []
for s in j["steps"]:
    last = s == j["steps"][-1]; top, ty = (32767, np.int16) if last else (127, np.int8); o = {}
    for k in names:
        v = np.atleast_2d(z[f"{s}/{k}"]); m = np.abs(v).max(1); m[m == 0] = 1
        o[k] = [v.shape[0], v.shape[1], b64(m.astype("<f4")), b64(np.round(v / m[:, None] * top).astype(ty))]
    ck.append({"step": s, "w": o})
kind = {"먹었다": 0, "마셨다": 1, "읽었다": 2, "펼쳤다": 2, "썼다": 3, "꼈다": 3, "입었다": 3}
words = [("▁" + S.j(o, "을", "를"), o, kind[v]) for o, v in S.VERB.items()] + [("▁" + S.j(n, "은", "는"), n, 4) for n in S.NAMES] + [("▁" + p + "에서", p, 5) for p in S.PLACES]
ids = [T.ix[w] for w, _, _ in words]
E = z[f"{j['steps'][-1]}/te"][ids]; mu = E.mean(0); u, sv, vt = np.linalg.svd(E - mu)
xy = [np.round((z[f"{s}/te"][ids] - mu) @ vt[:2].T, 3).tolist() for s in j["steps"]]
print("지도에 남은 분산", (sv[:2] ** 2).sum() / (sv ** 2).sum())
d = {"D": T.D, "H": T.H, "L": T.L, "C": T.C, "n": j["n"], "vocab": j["vocab"], "merges": j["merges"], "log": [[a, round(b, 4)] for a, b in j["log"]], "ck": ck,
     "map": {"w": [[n, k] for _, n, k in words], "xy": xy}, "verb": S.VERB, "feel": S.FEEL, "places": S.PLACES, "names": S.NAMES, "test": j["test"][:12]}
open("data.js", "w").write("const TF=" + json.dumps(d, ensure_ascii=False, separators=(",", ":")))
