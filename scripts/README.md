# 저장 결과 후처리

[postprocess_results.py](postprocess_results.py)는 저장된 RecurDyn Request를 읽어 관절 토크를 재계산합니다. **Python 3.10 이상, 표준 라이브러리만 사용**하며 RecurDyn을 실행하지 않습니다.

모멘트 합력 대신 조인트의 로컬 회전축 성분을 선택하기 위해 RMD의 I/J/RM 마커 연결과 단위를 검사합니다. REQ의 901개 시각을 읽어 N·mm를 N·m로 환산하고, 관절별 최대 토크·발생 시각·안전율 적용값을 계산합니다.

결과는 [토크 시계열](../results/torque_timeseries.csv), [용량 요약](../results/motor_capacity_summary.csv), [검증 JSON](../results/verification.json)으로 저장합니다. 보관 실행의 J2 최대 토크는 **54.079 N·m**입니다.

[정지 토크 검산](static_shoulder.py)은 모델의 링크별 질량과 무게중심을 파지 자세로 변환해 J2에 걸리는 중력 토크를 계산합니다. 파지 전 5개, 파지 후 4개 저장값을 각각 0.001 N·m 이내에서 대조합니다. 또한 빈 그리퍼, 스크류 운반, 베어링 운반의 세 상태에서 손목에 실리는 질량을 출력합니다. [정지 토크](../docs/torque_review.md#정지-토크를-손계산으로-대조) · [가반하중 비교](../docs/torque_review.md#과제-모델과-실제-ur3의-가반하중)

[상승 구간 대조](lift_check.py)는 스크류를 170 mm 들어 올릴 때의 접촉점 좌표를 양 끝 자세와 대조하고, 각 부품의 무게와 병진 가속도로 어깨 토크를 추정합니다. [계산식과 51개 시점의 비교](../docs/torque_review.md#상승-구간의-토크를-질점-모델로-대조)

## 실행 방법

저장소 최상위에서 실행합니다.

```bash
# 저장 결과와 재계산 결과의 일치 여부만 검사
python3 scripts/postprocess_results.py --check
python3 scripts/static_shoulder.py
python3 scripts/lift_check.py

# results/의 CSV 두 개와 검증 JSON을 다시 생성
python3 scripts/postprocess_results.py

# 다른 입력·출력 경로 지정 옵션
python3 scripts/postprocess_results.py --help
```

| 기본 입력 | 역할 |
| --- | --- |
| [최종 RMD](../model/SystemDynamics_UR3_pick_place_screw_bearing.rmd) | 단위, 회전 조인트, I/J/RM 마커 연결 검사 |
| [보관 REQ](../results/solver/UR3_v81_clean_optimized.req) | 여섯 Request의 힘·모멘트와 901개 시각 |
| [joint_table.csv](../data/joint_table.csv) | 20개 모션 상태와 구간 평균 각속도 계산 |

스크립트는 0–18.5 s의 보관 실행을 대상으로 구성되어 있습니다. 다른 입력을 지정하더라도 샘플 수·모션 상태 수 등의 조건이 유지되는지 검사합니다.

[결과 파일](../results/README.md) · [계산 근거](../docs/torque_review.md) · [프로젝트 개요](../README.md)

## 6축 실효 토크

[작업 주기 계산](cycle_torque.py)은 6축의 시각이 각각 오름차순인지 확인하고 18.5초 동안 토크 제곱을 시간에 따라 적분합니다. 최대 토크와 발생 시각은 기존 계산표와 대조합니다.

~~~bash
python3 scripts/cycle_torque.py --check
~~~

`--check`를 빼면 [작업 주기별 출력](../results/cycle_torque.csv)을 다시 씁니다. [상승 구간 그래프](plot_shoulder.py)는 이 계산에서 J2의 최대값과 직전 표본을 찾아 표시합니다.

## 관절 자세와 토크 그래프

[작업 자세](plot_poses.py)는 RMD의 관절 중심과 20개 자세의 관절각으로 공구 끝점과 파지점을 복원합니다. 두 좌표의 각 성분을 저장된 값과 대조해 차이가 0.00001 mm를 넘으면 중단합니다.

[최대 토크 비교](plot_torque_comparison.py)는 정정 전후의 요약 CSV를, [토크 시간 이력](plot_torque.py)은 저장된 TZ 시계열을 읽습니다. [상승 토크 대조](plot_lift_comparison.py)는 같은 51개 시점에서 두 계산의 토크를 겹쳐 그리고, RecurDyn에서 질점 모델 값을 뺀 차이를 아래에 표시합니다. 각 스크립트는 밝은 화면과 어두운 화면용 PNG를 함께 만듭니다.

~~~bash
python3 -m pip install matplotlib numpy
python3 scripts/plot_poses.py
python3 scripts/plot_torque_comparison.py
python3 scripts/plot_torque.py
python3 scripts/plot_shoulder.py
python3 scripts/plot_lift_comparison.py
~~~

그림을 만들 때는 맑은 고딕이나 Noto Sans CJK KR 등 [지원하는 한글 글꼴](plot_style.py)이 필요합니다.

## 베어링 하강 경로

[경로 계산](check_descent.py)은 NumPy를 사용합니다. [Plot 읽기](read_plot.py)는 이 저장본의 단위와 채널명을 확인하고 901행 중 하강 구간의 87개 시점을 선택할 수 있게 합니다. 관절각과 구속 상태를 대조하고, 부품 중심과 파지점의 편차를 따로 구합니다.

~~~bash
python3 -m pip install numpy matplotlib
python3 scripts/check_descent.py
python3 scripts/plot_descent.py
python3 scripts/check_insertion.py
python3 scripts/plot_insertion.py
~~~

첫 번째 스크립트는 [저장된 표](../results/descent.csv)와 계산 결과를 비교합니다. 표를 다시 만들 때만 명령 끝에 `--write`를 붙입니다. [그래프 생성](plot_descent.py)은 두 테마의 PNG를 저장합니다.
[삽입 검사](check_insertion.py)는 J3의 각가속도를 구하고 원본 Plot의 두 부품 자세와 높이에서 진입 구간을 찾습니다. [비교 그래프](plot_insertion.py)는 각가속도와 폭 10 mm를 가정한 반경 여유를 그립니다. [원본과 보정안 비교](../docs/descent.md)
