SimplsScene.py이외 파일들 변경 안함
1. 변경된 함수
display, onMouseButton, onMouseDrag

display
기본적으로 control point 6개가 찼을 때와 차지 않았을 때로 나뉜다. 차지 않은 경우, control_point서 지정된 위치와 configuration에 맞추어 각 control point의 cow를 그리고, 현재 configuration의 cow(커서를 따라다니는)을 그린다.
control point의 설정이 어떻게 이루어지는지는 line 617을 보면 알 수 있다. 기본적으로 모두 해당 시점의 cow2wld에 저장된 rotation과 translation 정보에 의존하고 있음을 알 수 있다.
6개의 control point가 모이면 다른 작업을 하지 않고 6개 point의 위치로 spline과 rotation을 수행한다.
두 개의 control point 사이를 지나는데 1초를 사용한다고 생각하고 작성했다.(즉, 3바퀴서 18초가 걸린다)
catmull_rom 함수에 네 점을 집어넣어 catmull_rom spline과 rotation을 수행하고, 그 변환에 해당하는 matrix를 받아와 drawing을 수행한다.
네 점은 q-1, q, q+1, q+2이며, 반환되는 matrix T는 q의 configuration을 기준으로 했을 때의 변환이다.
세 바퀴를 돌면 초기화가 진행된다(한 바퀴 돌 때마다 else문 호출). 이때, else문에서도 출력을 진행해주는데, 이유는 해당 시점에 cow를 그리지 않으면 영상이 끊겨 보일 때가 있기 때문이다.

onMouseButton
Drag중인 상태에서 버튼을 떼면 그 지점에 control point가 생긴다. 단, 맨 처음 눌렀다가 뗐을 때는 예외이다.
좌측 버튼을 누르면 기본적으로 vDrag가 된다. 이때 떼면 위의 조건에 맞게 control point가 생기고, hDrag가 된다.

onMouseDrag
vDrag 내용 추가. 기본적으로 hdrag와 유사하고, 단지 화면 ray와 수직으로 움직이도록 dragging plaine을 주었다. 다만, 내가 생각하기에는 hDrag plane과 수직으로 구성하는 편이 더 직관적이었을 것이라고 생각하지만, TODO의 명시를 지켰다.


2. 새로 만든 함수
catmull_rom, getRaz

catmull_rom
catmull_rom spline과 rotation을 수행. 수업자료의 catmull rom spline의 경우 두 번의 matrix 곱을 거쳤지만, 첫 번째 matrix는 단순 계산(방향 벡터 v1, v2구하기)으로 대체가 가능하다.
시간에 따른 위치 계산이 필요하므로 time vector를 만들었다.
이를 통해 pos를 계산하고, setTranslation을 통해 cow의 위치(초기지점에 대한 상대 위치)를 계산한다.
line 323부터는 rotation을 계산한다. 이를 위해 먼저 derivative의 계산이 필요하다. Position에 대한 식(spline식)을 알고 있으므로, 해당 식의 계수를 이용하면 간단히 구할 수 있다(deri 변수).
a는 x축과 deri 사이의 회전축이다. 3D rotation시 해당 축으로 변환이 필요하며, getRaz함수가 이를 수행한다.
line 367에서 회전 matrix를 만들고 있으며, cow가 z축 방향을 보고 있으므로 y축 회전이 필요해 R90 matrix 변환을 이용한다.
현재 위치가 q1이므로, 이를 원점으로 돌리고 transformation을 진행한 후 다시 q1으로 옮긴다.

getRaz
이름과 다르게 Rax를 구하는 함수이다(개발 과정에서 기능이 바뀜). 3D rotation서 배운 방법 중 첫 번째 방법을 통해 구현했다.



3. 디버깅용으로 남겨놓은 함수들
calcRotate, catmull_rom_2d, linear
코드 실행 시 실행되지 않는다.(지워도 무방)
calcRotate의 경우 다른 방식의 3D rotation matrix 계산을 수행한다(효율적 방식. 그런데 잘 작동하지 않았음).
catmull_rom_2d는 pitch rotation을 하지 않는 경우의 코드를 기반으로, 약간만 수정하여 pitch rotation을 구현하려고 하였으나 잘 되지 않았다.(해당 코드 수행 시 yaw rotation은 완벽히 동작)
linear의 경우 catmull_rom이 아닌 linear 보간을 사용하는 경우이다. 해당 코드의 경우 rotation은 완벽히 구현되지 않았다.

4.전역변수
ctrl_points: click을 통해 추가된 control point 저장
animStartTime: 애니메이션 시작 시간 저장
currentPos: 원래 onMouseDrag서 사용되던 지역변수이지만 클릭 시 위치 업데이트 위해 onMouseButton서도 사용해야 해서 전역변수로 사용
roundCnt: cow가 3번 돌아야 하므로 회전 횟수 카운트
clickStart: 맨 처음 클릭 시, 박스를 누르면 vDrag로 가는데, 이때 버튼을 떼면 무조건 control point set이 됨. 따라서 hDrag를 처음에 하고 싶은 경우 첫 지점에 control point가 생기므로, 이를 막기 위해 넣은 변수이다.
