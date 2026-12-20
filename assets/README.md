# UR3 작업 자세와 토크

<a href="../scripts/plot_poses.py"><picture><source media="(prefers-color-scheme: dark)" srcset="ur3_poses-dark.png"><img src="ur3_poses.png" width="100%" alt="관절각으로 복원한 네 시점의 파지와 이송 자세"></picture></a>

[관절각 표](../data/joint_table.csv)와 모델의 회전축을 이용한 X–Z 평면 투영입니다. Y 방향 깊이가 생략돼 화면상 링크가 겹칠 수 있습니다.

<a href="../docs/torque_review.md"><picture><source media="(prefers-color-scheme: dark)" srcset="torque_comparison-dark.png"><img src="torque_comparison.png" width="100%" alt="기존 성분과 회전축 성분으로 읽은 최대 토크 비교"></picture></a>

J2·J3·J4·J6의 모멘트 성분을 TY에서 TZ로 바꿨습니다. 두 막대는 같은 18.5초 해석 결과를 사용합니다.

<a href="../results/torque_timeseries.csv"><picture><source media="(prefers-color-scheme: dark)" srcset="joint_torque-dark.png"><img src="joint_torque.png" width="100%" alt="관절별 시간 이력과 최대 절댓값 발생 시점"></picture></a>

주황색 점은 절댓값이 가장 큰 시점입니다. 세로축 범위는 관절마다 다릅니다.

<a href="../results/torque_timeseries.csv"><picture><source media="(prefers-color-scheme: dark)" srcset="../assets/shoulder-lift-dark.png"><img src="../assets/shoulder-lift.png" width="100%" alt="J2 상승 전 49.190, 상승 직후 54.079, 전체 작업 RMS 28.300 N·m"></picture></a>

스크류를 들기 직전과 직후의 J2 표본을 표시했습니다. 점선은 18.5초 전체 작업의 실효 토크입니다. [산출 근거](../docs/torque_review.md)

<a href="../scripts/plot_lift_comparison.py"><picture><source media="(prefers-color-scheme: dark)" srcset="lift-comparison-dark.png"><img src="lift-comparison.png" width="100%" alt="스크류 상승 구간의 어깨 토크와 솔버에서 질점 모델을 뺀 차이"></picture></a>

위 그래프는 스크류 상승 구간의 51개 시점에서 어깨 토크를 대조한 결과입니다. 아래 그래프는 솔버에서 질점 모델을 뺀 값으로, 상승 직후 1.953초에서 차이가 가장 큽니다. [두 모델의 차이와 계산 가정](../docs/torque_review.md#상승-구간의-토크를-질점-모델로-대조)

[베어링 하강 경로](descent.png) · [어두운 화면용](descent-dark.png) · [부품 중심과 파지점의 차이](../docs/descent.md)

[그림 생성 방법](../scripts/README.md) · [기존 작업 순서 개념도](fig04_final_task_layout.png) · [프로젝트 개요](../README.md)

기존 개념도는 작업 순서를 설명하기 위해 AI로 제작했습니다. 모델 형상과 해석 조건은 [모델 구성](../docs/model.md)에서 확인할 수 있습니다.
