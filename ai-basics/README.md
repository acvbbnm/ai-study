# AI 기초

[← 목차](../README.md)

| [회귀와 경사 하강](https://acvbbnm.github.io/ai-study/ai-basics/gradient/) | [신경망과 역전파](https://acvbbnm.github.io/ai-study/ai-basics/neural/) |
|---|---|
| [![점에 직선을 맞추는 경사 하강](../images/gradient.gif)](https://acvbbnm.github.io/ai-study/ai-basics/gradient/) | [![숫자를 읽는 신경망](../images/neural.gif)](https://acvbbnm.github.io/ai-study/ai-basics/neural/) |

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

## 참고 자료

- [StatQuest, Gradient Descent, Step-by-Step](https://www.youtube.com/watch?v=sDv4f4s2SB8)
- [3Blue1Brown, But what is a neural network?](https://www.youtube.com/watch?v=aircAruvnKk)
- [구글 머신러닝 단기집중과정, 선형 회귀: 하이퍼파라미터](https://developers.google.com/machine-learning/crash-course/linear-regression/hyperparameters?hl=ko)
- [MNIST 손글씨 숫자](https://storage.googleapis.com/tensorflow/tf-keras-datasets/mnist.npz)
