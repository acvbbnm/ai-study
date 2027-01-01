# AI 기초

[← 목차](../README.md)

| [회귀와 경사 하강](https://acvbbnm.github.io/ai-study/ai-basics/gradient/) | [신경망과 역전파](https://acvbbnm.github.io/ai-study/ai-basics/neural/) |
|---|---|
| [![점에 직선을 맞추는 경사 하강](../images/gradient.gif)](https://acvbbnm.github.io/ai-study/ai-basics/gradient/) | [![숫자를 읽는 신경망](../images/neural.gif)](https://acvbbnm.github.io/ai-study/ai-basics/neural/) |
| [K-means와 PCA](https://acvbbnm.github.io/ai-study/ai-basics/clusters/) | [트랜스포머와 LLM](https://acvbbnm.github.io/ai-study/ai-basics/transformer/) |
| [![점이 묶음으로 나뉘는 K-means](../images/clusters.gif)](https://acvbbnm.github.io/ai-study/ai-basics/clusters/) | [![다음 단어를 고르며 글을 쓰는 트랜스포머](../images/transformer.gif)](https://acvbbnm.github.io/ai-study/ai-basics/transformer/) |

## 회귀와 경사 하강

점에 가장 잘 맞는 직선 `y = wx + b`를 찾는다. 오차는 점과 직선 사이 거리의 제곱 평균이고, 오차가 줄어드는 쪽으로 `w`와 `b`를 조금씩 옮긴다.

```python
points = [(0.5, 2.1), (1, 3.9), (1.5, 3.6), (2.2, 6.2), (2.8, 6.1), (3.3, 8.4), (3.9, 8.8)]
w = b = 0.0
rate = 0.02

for step in range(1000):
    gw = sum(2 * (w * x + b - y) * x for x, y in points) / len(points)
    gb = sum(2 * (w * x + b - y) for x, y in points) / len(points)
    w -= rate * gw
    b -= rate * gb
    if max(abs(rate * gw), abs(rate * gb)) < 0.001:
        break

print(step + 1, round(w, 2), round(b, 2))   # 181 2.01 1.19
```

최소제곱법으로 구한 답은 `w = 1.96`, `b = 1.32`다. 한 걸음이 0.001보다 짧아지면 멈추기 때문에 조금 차이가 난다.

| 학습률 | 60걸음 뒤 오차 | 움직임 |
|---|---|---|
| 0.0044 | 0.37 | 천천히 줄어듦 |
| 0.095 | 0.30 | 빠르게 줄어듦 |
| 0.15 | 19,836 | 걸음마다 반대편으로 넘어가며 커짐 |

## 신경망과 역전파

28×28 픽셀의 손글씨 숫자를 `784-32-16-10` 신경망으로 읽는다.

| 단계 | 계산 |
|---|---|
| 순전파 | 앞 층의 값에 가중치를 곱해 더하고 편향을 더한 뒤 ReLU 적용 |
| 출력 | softmax로 0~9의 확률 계산 |
| 역전파 | 출력의 오차를 뒤에서 앞으로 전달해 가중치마다 기울기 계산 |
| 갱신 | 기울기의 반대쪽으로 가중치를 조금 이동 |

MNIST 학습 숫자 60,000장으로 학습하고, 시험 숫자 10,000장으로 정확도를 쟀다.

| 학습 횟수 | 0 | 100 | 938 | 3,752 | 14,070 |
|---|---|---|---|---|---|
| 정확도 | 11.86% | 83.49% | 90.91% | 95.30% | 96.84% |

한 번에 숫자 64장을 사용한다. 코드는 [train.py](neural/train.py), 화면에서 쓰는 가중치로 바꾸는 코드는 [pack.py](neural/pack.py)에 있다.

## K-means와 PCA

K-means는 점을 가장 가까운 중심에 묶고, 묶음의 평균으로 중심을 옮기는 일을 중심이 멈출 때까지 반복한다.

```python
import random

random.seed(3)
points = [(random.gauss(x, 0.7), random.gauss(y, 0.7)) for x, y in [(2, 2), (6, 7), (10, 3)] for _ in range(20)]
distance = lambda a, b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

def kmeans(points, k):
    centers = random.sample(points, k)
    while True:
        groups = [[] for _ in centers]
        for p in points:
            groups[min(range(k), key=lambda i: distance(p, centers[i]))].append(p)
        moved = [(sum(x for x, _ in g) / len(g), sum(y for _, y in g) / len(g)) if g else c for c, g in zip(centers, groups)]
        if moved == centers:
            return sum(distance(p, c) for c, g in zip(centers, groups) for p in g)
        centers = moved

for k in range(1, 6):
    print(k, round(min(kmeans(points, k) for _ in range(20)), 1))
```

| 묶음 수 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 중심까지 거리의 제곱합 | 959.2 | 336.8 | 64.4 | 53.0 | 43.4 |

3에서 꺾이고 그 뒤로는 조금씩만 줄어든다. 시작점에 따라 결과가 달라지므로 20번 시작해 제곱합이 가장 작은 것을 쓴다.

PCA는 점이 가장 넓게 퍼진 방향을 찾아 값의 개수를 줄인다. 축을 따라 퍼진 정도가 커질수록 점에서 축까지의 거리는 줄어든다. 손글씨 숫자 10,000장의 784개 값에 적용하면 다음만큼 분산이 남는다.

| 성분 수 | 1 | 2 | 5 | 10 | 20 | 50 | 100 |
|---|---|---|---|---|---|---|---|
| 남은 분산 | 10.0% | 17.6% | 34.2% | 49.7% | 65.3% | 83.2% | 91.8% |

이상 검출은 평소 기록의 평균과 공분산으로 새 기록까지의 거리를 잰다. 예시 기록에서 하루 23번 로그인하고 70MB를 내려받은 경우, 값을 따로 보면 거리가 2.2라 기준 3을 넘지 않고, 두 값을 함께 보면 9.7이다.

숫자의 주성분을 구하는 코드는 [digits.py](clusters/digits.py)에 있다.

## 트랜스포머와 LLM

LLM은 지금까지의 토큰으로 다음 토큰의 확률을 계산하고, 하나를 골라 붙인 뒤 다시 계산한다. 어텐션은 각 토큰이 앞의 어느 토큰에서 정보를 가져올지 정한다.

```python
import numpy as np

def attention(x, Wq, Wk, Wv):
    q, k, v = x @ Wq, x @ Wk, x @ Wv
    score = q @ k.T / np.sqrt(k.shape[1])
    score[np.triu_indices(len(x), 1)] = -np.inf      # 뒤에 오는 토큰은 보지 않음
    weight = np.exp(score - score.max(1, keepdims=True))
    weight /= weight.sum(1, keepdims=True)
    return weight @ v, weight

rng = np.random.default_rng(0)
out, weight = attention(rng.normal(size=(4, 8)), *rng.normal(size=(3, 8, 2)))
print(weight.round(2))
```

```text
[[1.   0.   0.   0.  ]
 [1.   0.   0.   0.  ]
 [0.92 0.06 0.02 0.  ]
 [0.72 0.08 0.15 0.04]]
```

| 단계 | 계산 |
|---|---|
| 토큰 | 자주 붙어 나오는 글자를 230번 합쳐 어휘 335개 구성 |
| 단어 벡터 | 토큰마다 값 64개, 여기에 위치 벡터를 더함 |
| 어텐션 | Query와 Key의 내적을 softmax로 바꿔 Value를 섞음. 층마다 헤드 4개 |
| MLP | 토큰마다 값을 256개로 늘렸다가 64개로 줄임 |
| 출력 | 마지막 벡터와 단어 벡터의 내적에 softmax 적용 |

이름, 장소, 물건이 나오는 짧은 이야기 40,000편으로 학습했다. 시험용 이야기 600편에는 학습에 나오지 않은 이름과 물건의 짝만 넣었다. 물건 기억은 "집에 와서" 다음에 앞에서 산 물건을 맞힌 비율이다.

| 학습 횟수 | 0 | 40 | 100 | 250 | 1,400 |
|---|---|---|---|---|---|
| 손실 | 5.83 | 3.37 | 1.39 | 0.94 | 0.64 |
| 물건 기억 | 0.2% | 0% | 27.5% | 88.8% | 99.8% |

1층 1번 헤드는 "와서"에서 앞에 산 물건을 평균 89%의 비율로 본다. 이 물건을 가리면 예측이 다른 물건으로 바뀐다.

| | 화면의 모델 | GPT-3 |
|---|---|---|
| 매개변수 | 123,968개 | 175,181,291,520개 |
| 어휘 | 335개 | 50,257개 |
| 단어 벡터 | 64개 | 12,288개 |
| 층 | 2개 | 96개 |
| 한 번에 보는 토큰 | 48개 | 2,048개 |

이야기는 [stories.py](transformer/stories.py), 토큰은 [bpe.py](transformer/bpe.py), 학습은 [train.py](transformer/train.py), 가중치 변환은 [pack.py](transformer/pack.py)에 있다.

## 참고 자료

- [StatQuest, Gradient Descent, Step-by-Step](https://www.youtube.com/watch?v=sDv4f4s2SB8)
- [3Blue1Brown, But what is a neural network?](https://www.youtube.com/watch?v=aircAruvnKk)
- [StatQuest, K-means clustering](https://www.youtube.com/watch?v=4b5d3muPQmA)
- [StatQuest, Principal Component Analysis (PCA), Step-by-Step](https://www.youtube.com/watch?v=FgakZw6K1QQ)
- [3Blue1Brown, Transformers, the tech behind LLMs](https://www.youtube.com/watch?v=wjZofJX0v4M)
- [3Blue1Brown, Attention in transformers, step-by-step](https://www.youtube.com/watch?v=eMlx5fFNoYc)
- [구글 머신러닝 단기집중과정, 선형 회귀: 하이퍼파라미터](https://developers.google.com/machine-learning/crash-course/linear-regression/hyperparameters?hl=ko)
- [MNIST 손글씨 숫자](https://storage.googleapis.com/tensorflow/tf-keras-datasets/mnist.npz)
