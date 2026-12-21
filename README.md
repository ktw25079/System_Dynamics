# UR3 조립 경로 설계와 관절 토크 해석

스크류와 베어링을 차례로 옮길 때 어느 관절에 가장 큰 토크가 걸리는지 분석했습니다. 수업에서 제공한 UR3 CAD를 바탕으로 20개 자세를 설계하고, RecurDyn의 6축 모멘트 출력을 Python으로 검산했습니다.

18.5초 해석에서 가장 큰 토크가 걸린 곳은 **어깨 관절 J2**였습니다. 901개 시점에서 구한 최대 토크는 **54.079 N·m**, 한 주기의 실효 토크는 **28.300 N·m**였습니다.

모델에서는 그리퍼와 스크류를 합쳐 **9.54 kg**을 들어 올립니다. 실제 UR3의 정격 가반하중 3 kg을 넘어, 아래 결과는 과제 모델에만 적용됩니다. [작업별 하중과 설계 대안](docs/torque_review.md#과제-모델과-실제-ur3의-가반하중)

[포트폴리오 PDF · 2쪽](docs/Portfolio.pdf) · [모델 정의](model/SystemDynamics_UR3_pick_place_screw_bearing.rmd) · [후처리 코드](scripts/postprocess_results.py) · [솔버 원본](results/solver/UR3_v81_clean_optimized.req)

<a href="data/joint_table.csv"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/ur3_poses-dark.png"><img src="assets/ur3_poses.png" width="100%" alt="스크류 파지와 배치, 베어링 정렬과 삽입의 4개 작업 자세"></picture></a>

관절각으로 복원한 20개 자세 중 네 장면입니다. 주황색은 스크류 작업, 청록색은 베어링 작업의 파지점입니다. [자세 복원 코드](scripts/plot_poses.py)

## 최대 토크가 팔꿈치에서 어깨로 바뀐 이유

처음 계산에서는 팔꿈치 J3가 13.791 N·m로 가장 컸습니다. 조인트와 출력 좌표계를 대조하니 네 관절에서 회전축과 다른 성분을 읽고 있었습니다. 어깨 관절은 기준 마커 192의 Y축 모멘트가 6.093 N·m였고, 회전축인 로컬 Z축 모멘트는 54.079 N·m였습니다.

<a href="docs/torque_review.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/torque_comparison-dark.png"><img src="assets/torque_comparison.png" width="100%" alt="같은 18.5초 해석에서 모멘트 성분에 따른 최대 절댓값 비교"></picture></a>

두 막대는 **동일한 18.5초 해석**의 901개 저장 시점을 비교한 결과입니다. J1과 J5는 처음부터 Z축을 사용했습니다.

## 어깨 토크를 두 가지 방법으로 검산

- **정지 자세**에서 부품별 중력 모멘트를 더한 값과 솔버 출력이 49.190 N·m로 일치했습니다. 이 중 77.9%는 그리퍼와 스크류의 무게에서 나왔습니다. [정지 토크 계산](docs/torque_review.md#정지-토크를-손계산으로-대조)
- **스크류를 170 mm 들어 올릴 때** 각 부품을 질점으로 두고 무게중심의 가속도를 반영했습니다. 상승 직후 1.953초에 계산값은 53.681 N·m, 솔버 출력은 54.079 N·m였습니다.

<a href="docs/torque_review.md#상승-구간의-토크를-질점-모델로-대조"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/lift-comparison-dark.png"><img src="assets/lift-comparison.png" width="100%" alt="상승 구간 51개 시점의 어깨 토크와 두 모델의 차이. 상승 직후 0.398 N·m로 차이가 가장 큼"></picture></a>

전체 토크를 그리면 두 결과가 거의 겹칩니다. 차이만 따로 그려 보니 첫 표본에서 **0.398 N·m** 차이가 났습니다. 최대 토크의 0.74%지만, 상승 직전보다 늘어난 4.889 N·m를 기준으로 하면 8.14%입니다. [비교 기준과 생략한 항목](docs/torque_review.md#상승-구간의-토크를-질점-모델로-대조)

[상승 전후 그래프와 계산 근거](docs/torque_review.md) · [6축 최대·실효 토크](results/cycle_torque.csv) · [정정 전 계산표](data/original/motor_capacity_summary.csv)

<details>
<summary>관절별 시간 이력과 최대 토크 발생 시각</summary>

<a href="results/torque_timeseries.csv"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/joint_torque-dark.png"><img src="assets/joint_torque.png" width="100%" alt="6축 회전축 토크의 시간 이력과 절댓값 최대 시점"></picture></a>

각 점은 절댓값이 가장 큰 시점이며 부호는 토크 방향을 나타냅니다. 관절마다 세로축 범위가 다릅니다.

</details>

## 베어링을 107 mm 내리는 동안 중심이 얼마나 벗어났을까

세 경유점의 목표 X·Y를 (−250, −245) mm로 고정하고 Z를 341.7 → 284.7 → 234.7 mm로 낮췄습니다. 각 관절의 각도를 보간하자 경유점 사이에서 파지점의 경로가 휘었습니다. 14.25~16.05초의 87개 저장 시점에서 **베어링과 스크류 중심의 수평 거리는 최대 3.103 mm**였습니다.

<a href="docs/descent.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/descent-dark.png"><img src="assets/descent.png" width="100%" alt="상단은 베어링과 스크류의 수평 중심 거리, 하단은 원래 경로와 중간점 보정안의 파지점 편차"></picture></a>

세 경유점의 자세와 통과 시각을 유지하면서 각 구간 중간의 관절각을 조정했습니다. 기구학 계산에서 **파지점과 목표 축 사이의 최대 수평 거리는 2.760 → 0.370 mm**로 줄고, 첫 구간 J3의 최고 각속도는 3.3%, [최대 절대 각가속도](docs/descent.md#각가속도는-얼마나-늘어나는가)는 **25.2% 증가**했습니다. 보정한 경로의 부품 중심 거리와 토크는 다시 해석하지 않았습니다.

원래 경로에서 베어링의 폭을 10 mm로 가정하면 [스크류 진입 후 139개 저장 시점](docs/descent.md#스크류에-진입할-때-남는-여유)의 최소 반경 여유는 **2.307 mm**였습니다.

[경로가 휘는 이유와 보정식](docs/descent.md) · [87개 시점의 좌표](results/descent.csv) · [구속 전환과 모델 범위](docs/model.md)

## 결과 다시 계산하기

Python 3.10 이상에서 아래 명령을 실행하면 원시 출력과 저장된 토크를 비교하고, 정지 토크와 상승 중 부하를 검산합니다. 추가 패키지는 필요 없습니다.

```bash
git clone https://github.com/ktw25079/System_Dynamics.git
cd System_Dynamics
python scripts/postprocess_results.py --check
python scripts/cycle_torque.py --check
python scripts/static_shoulder.py
python scripts/lift_check.py
```

```text
PASS: six local-TZ requests, 901 samples per joint, 0-18.5 s; committed results match
PASS: six joint peaks and time-weighted RMS torques
...
PASS: static shoulder moments at nine stored instants
...
51 samples: mean absolute difference 0.0433, maximum 0.3981 N m
```

동작 재생이나 솔버 재실행에는 RecurDyn 2023과 원본 RDYN이 필요합니다. 수업에서 제공한 CAD의 재배포 권한이 불분명해 형상이 포함된 RDYN은 별도로 보관했습니다. [재해석 절차](docs/reproduction.md)

## 파일 안내

| 폴더 | 내용 |
| --- | --- |
| [model](model/README.md) | 조인트·모션·출력 정의와 모델 파라미터 |
| [data](data/README.md) | 경유점, 관절 자세, 기하 여유, 정정 전 토크 |
| [results](results/README.md) | 원시 솔버 출력과 후처리 결과 |
| [scripts](scripts/README.md) | 토크 계산·검사와 그래프 생성 방법 |
| [docs](docs/README.md) | 과제 요구사항, 모델링 범위, 재현 절차, 정정 내역과 출처 |
| [assets](assets/README.md) | 관절 자세, 상승 구간의 부하와 6축 토크 이력 |
