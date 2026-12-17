# E850 DVS 노트 모니터

2560×1080 모니터에서 [Cosmic ERA SP ANOTHER](https://www.youtube.com/watch?v=YSdHjTfDm_w)에 맞춘 시연이다. 게임에 입력을 보내지 않는다.

## 처음 설치할 때

Linux PC에서 Python 3, venv, FFmpeg, OpenSSH, NetworkManager, curl, dpkg-deb, X11 또는 XWayland를 사용한다. 아래 명령은 저장소의 `tools/iidx`에서 실행한다. 의존성은 Python 3.14에서 시험한 버전이다.

```bash
python3 -m venv env
env/bin/pip install -r requirements.txt
./build.sh
```

E850은 Linux 5.10, S5KRC1S 드라이버, Python 3, BusyBox, USB ACM 및 ECM을 제공하는 실험용 initramfs로 부팅한 상태여야 한다. `boot.sh`는 /dev/ttyACM0이 이 보드의 root 셸인 환경을 전제로 한다. 아래 절차는 보드 RAM에서 공개키 전용 Dropbear 서버를 시작한다. PC에서 생성되는 boardkey는 암호 없는 개인 키이므로 보관에 주의한다.

```bash
./prepare-ssh.sh
./boot.sh
./board id
./deploy.sh
```

영상과 보정 파일은 저장소에 포함하지 않는다. 위의 플레이 영상과 같은 화면 배치의 1280×720, 60 fps 영상을 game.mp4로 준비한다. 다른 배치나 속도에서는 자르기 영역과 notes.py의 레인 경계 및 속도를 다시 설정해야 한다.

```bash
ffmpeg -i game.mp4 -vf 'crop=292:338:48:144,scale=584:676' -an -c:v libx264 -preset ultrafast -crf 14 lanes.mp4
env/bin/python reference.py
```

첫 실행 전에 아래 보정 절차로 mapping.npy를 생성한다. 줄무늬와 모니터 앱은 센서를 동시에 사용할 수 없다.


## 실행

이 디렉터리에서 `./start`로 실행한다. `Esc` 또는 `touch stop-monitor`로 닫는다. V로 DVS와 영상 비교 모드를 전환한다. DVS 모드에서는 카메라 신호만으로 키를 선택한다. 오른쪽은 센서가 볼 확대 영상이고 왼쪽은 판정선이 포함된 영상, 실시간 센서, 키 표시다. 화면을 가리거나 이동하면 측정이 달라진다.

`./board`로 현재 E850에 SSH 접속한다. USB 이더넷의 링크 로컬 주소와 공개키를 사용한다. boardkey는 개인 키이므로 공유하지 않는다. 보드의 RAM에서 서버와 센서 코드가 실행된다. 재부팅하면 USB 연결 후 `./boot.sh`, `bash deploy.sh`, `./start` 순으로 복구한다. 부팅 후 자동 복구는 검증하지 않았다. 재연결 중에는 이전 캡처가 종료될 때까지 기다린다.

카메라를 움직였다면 앱을 종료한 뒤 `./stripes`로 초점을 확인하고 Esc로 닫는다. 센서가 오른쪽 줄무늬를 보게 한다. 이후 다음 명령을 실행한다.

```bash
QT_QPA_PLATFORM=xcb env/bin/python calibrate.py
env/bin/python register.py
./start
```

## 측정

[센서 자료](https://github.com/ika-musume/dvs-exercise)의 ov5647-cap.py를 deploy.sh에서 변환해 사용한다. 보드에서 events.c가 S5KRC1S 이벤트를 2×2로 모아 480×360 영상을 만들고 SSH 표준 출력으로 전송한다. PC가 원근을 보정하고 레인별 수평 띠의 하강을 추적한다. 영상 기준 초당 1480픽셀, 시간 보정 106ms, 점등 85ms를 적용한다. 다른 곡과 배속, 롱 노트 유지 시간, 스크래치 방향은 검증하지 않았다.

game.mp4 원본에서 292×338 영역을 (48,144)부터 잘라 584×676으로 확대한 파일이 lanes.mp4다. reference.py로 영상 비교용 reference.csv를 만든다. run1.npz의 17~35초 구간으로 임계값을 맞췄다. 별도 validation.npz는 80~105초를 수집했다. 앞뒤 0.5초를 제외하고 같은 레인에서 ±55ms 이내로 일대일 대응시켰다. 영상 후보 369건, DVS 370건, 일치 369건이다. 실제 게임 입력 기록과 비교한 결과는 아니다. 측정 파일은 로컬에서 생성해야 한다.

```bash
# 앱을 닫은 상태에서 새 측정
./monitor --record validation --start 80 --duration 25
env/bin/python score.py validation.npz
```
