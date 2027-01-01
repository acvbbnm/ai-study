"""짧은 이야기를 만든다. 앞에 나온 이름, 장소, 물건이 뒤에서 다시 쓰인다."""
import random

NAMES = ["민지", "준호", "수아", "하준", "지우", "서연", "도윤", "은서", "태민", "유진"]
PLACES = {
    "시장": ["사과", "레몬", "고추", "떡", "수박"], "빵집": ["빵", "쿠키", "떡"], "편의점": ["우유", "주스", "얼음", "빵"],
    "서점": ["책", "지도", "엽서"], "도서관": ["책", "지도"], "우체국": ["편지", "엽서"], "백화점": ["모자", "장갑", "외투"],
    "과수원": ["사과", "레몬", "수박"], "카페": ["주스", "우유", "쿠키"],
}
VERB = {**dict.fromkeys(["사과", "레몬", "고추", "떡", "수박", "빵", "쿠키", "얼음"], "먹었다"), **dict.fromkeys(["우유", "주스"], "마셨다"),
        **dict.fromkeys(["책", "편지", "엽서"], "읽었다"), "지도": "펼쳤다", "모자": "썼다", "장갑": "꼈다", "외투": "입었다"}
FEEL = {"사과": "달았다", "레몬": "시었다", "고추": "매웠다", "떡": "쫄깃했다", "수박": "시원했다", "빵": "고소했다", "쿠키": "바삭했다", "얼음": "차가웠다",
        "우유": "고소했다", "주스": "달았다", "책": "재미있었다", "편지": "따뜻했다", "엽서": "예뻤다", "지도": "컸다", "모자": "잘 맞았다", "장갑": "따뜻했다", "외투": "따뜻했다"}
TIMES = ["아침", "점심", "저녁", "주말"]


def j(w, a, b):
    """받침이 있으면 a, 없으면 b"""
    return w + (a if (ord(w[-1]) - 0xAC00) % 28 else b)


def parts(r):
    n, m = r.sample(NAMES, 2)
    p = r.choice(list(PLACES))
    o = r.choice(PLACES[p])
    q = r.choice([x for x in VERB if x != o])
    return n, m, p, o, q


def story(r, pick=None):
    n, m, p, o, q = pick or parts(r)
    go = [f"{j(n,'은','는')} {r.choice(TIMES)}에 {p}에 갔다.", f"{j(n,'은','는')} {p}에 갔다."]
    get = [f"{p}에서 {j(o,'을','를')} 샀다.", f"{j(n,'은','는')} {p}에서 {j(o,'을','를')} 골랐다.", f"{j(n,'은','는')} {p}에서 {j(o,'을','를')} 샀다."]
    s = [r.choice(go), r.choice(get)] if r.random() < .7 else [r.choice(get[1:])]
    k = r.random()
    if k < .45:
        s.append(r.choice([f"{j(m,'은','는')} {j(q,'을','를')} 가져왔다.", f"집에는 {j(m,'이','가')} 있었다."]))
        two = "가져왔다" in s[-1]
    else:
        two = False
    s.append(r.choice([f"{j(n,'은','는')} 집에 와서 {j(o,'을','를')} {VERB[o]}.", f"집에 와서 {j(n,'은','는')} {j(o,'을','를')} {VERB[o]}."]))
    if two and r.random() < .7:
        s.append(f"{j(m,'은','는')} {j(q,'을','를')} {VERB[q]}.")
    s.append(r.choice([f"{j(o,'은','는')} 아주 {FEEL[o]}.", f"{n}의 {j(o,'은','는')} {FEEL[o]}."]))
    if two and r.random() < .5:
        s.append(f"{m}의 {j(q,'은','는')} {FEEL[q]}.")
    return " ".join(s)


def held(pick):
    """시험에만 쓰는 이름과 물건의 짝. 열 개 중 하나."""
    return (NAMES.index(pick[0]) * 7 + list(VERB).index(pick[3]) * 3) % 10 == 0


def make(n, seed, test=False):
    r, out = random.Random(seed), []
    while len(out) < n:
        k = parts(r)
        if held(k) == test:
            out.append(story(r, k))
    return out


if __name__ == "__main__":
    print("\n".join(make(6, 1)))
