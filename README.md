![Gatsu 000 — a battered greatsword over a pixel skyline and blue error screen.](./assets/gatsu.svg)

<p align="center">
I’m learning computer science fundamentals and exploring machine learning with Python.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-0d0eb0?style=flat-square&amp;logo=python&amp;logoColor=ffffff">
  <img alt="Machine learning" src="https://img.shields.io/badge/Machine%20learning-323fbc?style=flat-square">
  <img alt="Profile views" src="https://komarev.com/ghpvc/?username=gatsu000&amp;color=377514&amp;style=flat-square&amp;label=signal">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/signal-dark.svg">
  <img alt="" src="./assets/signal-light.svg" width="100%">
</picture>

<details>
<summary><strong>01 &nbsp; Study plan</strong></summary>

- [ ] Python basics
- [ ] Data structures and algorithms
- [ ] Linear algebra
- [ ] Machine learning fundamentals
- [ ] Neural networks

```mermaid
flowchart TD
    P[Python] --> D[Data structures]
    D --> A[Algorithms]
    P --> M[Machine learning]
    L[Linear algebra] --> M
    M --> N[Neural networks]
    style P fill:#0d0eb0,stroke:#55c22a,color:#ffffff
```

</details>

<details>
<summary><strong>02 &nbsp; Notebook · Gradient descent</strong></summary>

How does one step change the loss?[^loss]

$$w_{t+1} = w_t - \eta \nabla L(w_t)$$

For $L(w) = w^2$, the slope is $2w$.

```python
w = 3.0
rate = 0.1
w -= rate * (2 * w)
print(w, w**2)
```

| Step | Weight | Loss |
| --- | ---: | ---: |
| Before | 3.0 | 9.00 |
| After | 2.4 | 5.76 |

> [!TIP]
> Try `rate = 1`. The weight flips sign and the loss stays the same.

[^loss]: Loss measures how far a prediction is from its target. Here the target is zero.

</details>

<details>
<summary><strong>03 &nbsp; Contribution history</strong></summary>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://streak-stats.demolab.com/?user=gatsu000&amp;hide_border=true&amp;background=101339&amp;stroke=c8c8d8&amp;ring=55c22a&amp;fire=55c22a&amp;currStreakNum=c8c8d8&amp;sideNums=c8c8d8&amp;currStreakLabel=55c22a&amp;sideLabels=c8c8d8&amp;dates=c8c8d8">
    <img alt="GitHub contribution totals and streaks" src="https://streak-stats.demolab.com/?user=gatsu000&amp;hide_border=true&amp;background=e5e8f5&amp;stroke=101339&amp;ring=377514&amp;fire=377514&amp;currStreakNum=101339&amp;sideNums=101339&amp;currStreakLabel=377514&amp;sideLabels=101339&amp;dates=101339">
  </picture>
</p>

<!-- The daily workflow publishes both themes to the output branch. -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/gatsu000/gatsu000/output/github-snake-dark.svg">
  <img alt="GitHub contribution calendar" width="100%" src="https://raw.githubusercontent.com/gatsu000/gatsu000/output/github-snake.svg">
</picture>

</details>

<details>
<summary><strong>04 &nbsp; Credits</strong></summary>

[Typing SVG](https://github.com/DenverCoder1/readme-typing-svg) · [Streak Stats](https://github.com/DenverCoder1/github-readme-streak-stats) · [Snake](https://github.com/Platane/snk) · [Shields](https://github.com/badges/shields) · [Profile views](https://github.com/antonkomarev/github-profile-views-counter)

</details>

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./assets/wired.svg">
    <source media="(prefers-color-scheme: dark)" srcset="https://readme-typing-svg.demolab.com?font=monospace&amp;size=16&amp;duration=3200&amp;pause=1200&amp;color=55c22a&amp;center=true&amp;vCenter=true&amp;width=280&amp;height=32&amp;lines=signal+acquired;connected+to+the+wired">
    <img alt="Connected to the wired" src="https://readme-typing-svg.demolab.com?font=monospace&amp;size=16&amp;duration=3200&amp;pause=1200&amp;color=377514&amp;center=true&amp;vCenter=true&amp;width=280&amp;height=32&amp;lines=signal+acquired;connected+to+the+wired">
  </picture>
</p>
