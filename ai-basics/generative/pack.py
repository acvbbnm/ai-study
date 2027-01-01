"""학습한 값과 예시 숫자를 화면에서 쓸 data.js로 옮긴다.
실행: python pack.py mnist.npz"""
import base64, json, sys
import numpy as np

z, d = np.load("model.npz"), np.load(sys.argv[1])
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
w = {}
for k in z.files:
    if k == "step":
        continue
    v = z[k].reshape(-1, z[k].shape[-1]); m = np.abs(v).max(0); m[m == 0] = 1      # 출력 채널마다 눈금 하나
    w[k] = [list(z[k].shape), b64(m.astype("<f4")), b64(np.round(v / m * 127).astype(np.int8))]
ex = [int(np.flatnonzero(d["y_test"] == n)[3]) for n in range(10)]
n = int(sum(z[k].size for k in z.files if k != "step"))
open("data.js", "w").write("const GEN=" + json.dumps({"n": n, "step": int(z["step"]), "w": w, "ex": [b64(d["x_test"][i]) for i in ex]}, separators=(",", ":")))
print(n, int(z["step"]))
