"""글자에서 시작해 가장 자주 붙어 나오는 짝을 합친다."""
from collections import Counter


def learn(texts, n):
    words = Counter()
    for t in texts:
        for w in pre(t):
            words[w] += 1
    sp, merges = {w: list(w) for w in words}, []
    for _ in range(n):
        c = Counter()
        for w, k in words.items():
            for a in zip(sp[w], sp[w][1:]):
                c[a] += k
        if not c:
            break
        a, k = min(c.items(), key=lambda x: (-x[1], x[0]))
        if k < 2:
            break
        merges.append((*a, k))
        for w in sp:
            sp[w] = join(sp[w], a)
    return merges


def pre(t):
    """띄어쓰기는 뒤 낱말 앞의 ▁로 적고 마침표는 따로 뗀다."""
    out = []
    for w in t.split(" "):
        w = "▁" + w
        out += [w[:-1], "."] if w.endswith(".") else [w]
    return out


def join(s, a):
    o, i = [], 0
    while i < len(s):
        if i + 1 < len(s) and (s[i], s[i + 1]) == a[:2]:
            o.append(s[i] + s[i + 1]); i += 2
        else:
            o.append(s[i]); i += 1
    return o


def split(t, merges):
    out = []
    for w in pre(t):
        s = list(w)
        for m in merges:
            s = join(s, m)
        out += s
    return out
