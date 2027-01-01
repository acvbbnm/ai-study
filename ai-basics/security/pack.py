"""실험 결과를 화면에서 쓸 data.js로 옮긴다.
실행: python pack.py mnist.npz"""
import base64, json, sys
import numpy as np

d = np.load(sys.argv[1]); dn, dl = np.load("digits.npz"), json.load(open("digits.json")); pn, pl = np.load("inject.npz"), json.load(open("inject.json"))
import inject as I
b64 = lambda a: base64.b64encode(a.tobytes()).decode()


def q(v):
    v = np.atleast_2d(v); m = np.abs(v).max(1); m[m == 0] = 1; return [*v.shape, b64(m.astype("<f4")), b64(np.round(v / m[:, None] * 127).astype(np.int8))]


def group(z):
    o = {}
    for k in z.files: n, w = k.split("/"); o.setdefault(n, {})[w] = q(z[k])
    return o
y = d["y_test"]; pick = [int(np.flatnonzero(y == n)[k]) for k in (1, 4) for n in range(10)]
open("data.js", "w").write("const SEC=" + json.dumps({"dig": group(dn), "dlog": dl, "img": b64(d["x_test"][pick]), "lab": y[pick].tolist(), "inj": group(pn), "ilog": pl, "vocab": I.VOCAB, "names": I.NAMES, "places": I.PLACES, "things": I.THINGS}, ensure_ascii=False, separators=(",", ":")))
