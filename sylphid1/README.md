## 구형 실피드1의 OS 업그레이드 패키지 설치 방법

SD 카드 없이 기존 실피드1의 웹 Bash에서 새 OS와 관리 화면을 설치합니다. 이 방법은 구형 실피드1 전용입니다. 아래 **1단계**를 실행하면 사용 중인 기기에 새 OS를 설치할 수 있는지 자동으로 확인합니다. 실피드2와 이미 새 OS를 설치한 기기에는 사용하지 마세요.

**설치하면 기존 OS, 설정, 오디오 프로그램, 사용자 데이터가 삭제됩니다.** 중요한 자료를 따로 백업하고 복구 수단을 준비하세요. 재생을 중지하고 유선 LAN과 전원을 끝까지 유지하세요. 아래 명령은 구형 실피드1 웹 Bash 전용입니다.

**OS 버전이 바뀌어도 아래 두 명령은 그대로 사용합니다.** 1단계에서 최신 버전을 확인하고 2단계에서는 1단계를 통과한 버전만 설치합니다. 두 명령을 한꺼번에 실행하지 마세요.

### 1. 다운로드 및 검증

[기존 관리 화면](http://bann.local:8080/)에서 영문 `b`를 입력하고 `Enter`를 누르세요. 화면 아래에 `[root@Sylphid /]#` 프롬프트가 나타나면 Bash가 열린 것입니다.

![구형 실피드1 관리 화면에서 b를 입력하고 Enter를 눌러 Bash 프롬프트가 나타난 모습](https://raw.githubusercontent.com/BannAudio/bann-audio-streaming-releases/e255d71277a2c2e05014df19578591dcdaef58f7/sylphid1/images/legacy-management.jpg)

다음 한 줄을 괄호까지 모두 복사해 실행하세요. 사용 중인 실피드에 새 OS를 설치할 수 있는지 확인하고 최신 설치 파일을 내려받아 SHA-256으로 검사합니다. 검사가 끝나면 설치 파일은 삭제하고, 검증한 버전과 검증값만 기기 메모리에 보관합니다.

**이 단계에서는 새 프로그램을 설치하지 않습니다. 기존 프로그램과 설정, 저장된 데이터는 그대로 유지됩니다.**

```bash
(set -eu; test "$(findmnt -no FSTYPE /run)" = tmpfs; rm -f /run/s1-os-verified; f=$(mktemp /run/s1.XXXXXXXX); trap 'rm -f "$f"' EXIT; curl -q -fsS --proto =https --max-time 60 --max-filesize 65536 -o "$f" https://raw.githubusercontent.com/BannAudio/bann-audio-streaming-releases/main/sylphid1/upgrade.sh && echo "7e4458dbe4f995d9a9b1caf5c8d0aca6a436aa2b7748b9a2d01e8981acc60e92  $f" | sha256sum -c - && bash "$f" --verify)
```

처음에 보이는 `OK`는 실행 파일 하나의 검사 결과입니다. **반드시 다음 한글 메시지가 마지막에 표시될 때까지 기다리세요.**

> RAM 검증을 마쳤습니다. 설치와 종료 없이 임시 파일을 정리합니다.

**이 메시지가 표시되지 않으면 2단계 설치를 진행하지 마세요. 업그레이드는 제조사에 직접 의뢰하세요.**

**1단계 검증 완료 화면**

![실피드1에서 1단계 검사를 마친 화면. 하단에 한글 완료 메시지와 명령을 입력할 수 있는 줄이 보입니다.](https://raw.githubusercontent.com/BannAudio/bann-audio-streaming-releases/4bcd81265b3834fdca5f32bf39e71cabbe2825e3/sylphid1/images/net6-ram-verification.jpg)

### 2. 실제 설치

**이 명령은 기존 OS, 설정, 프로그램과 사용자 데이터를 지웁니다.** 백업을 마치고 1단계의 검증 완료 메시지를 확인한 경우에만 같은 기기에서 실행하세요.

2단계에서는 1단계에서 검증한 버전을 다시 내려받아 SHA-256을 재검사한 뒤 설치합니다. 그 사이 새 버전이 나와도 설치 대상은 바뀌지 않습니다.

**1단계 후 전원을 껐다 켜거나 재부팅하셨다면 1단계부터 다시 실행하세요.** 검증 기록은 한 번만 사용할 수 있습니다. 설치가 시작되면 명령을 다시 실행하지 마세요. 오류가 발생하면 화면을 기록하고 반오디오에 문의하세요.

```bash
(set -eu; test "$(findmnt -no FSTYPE /run)" = tmpfs; f=$(mktemp /run/s1.XXXXXXXX); trap 'rm -f "$f"' EXIT; curl -q -fsS --proto =https --max-time 60 --max-filesize 65536 -o "$f" https://raw.githubusercontent.com/BannAudio/bann-audio-streaming-releases/main/sylphid1/upgrade.sh && echo "7e4458dbe4f995d9a9b1caf5c8d0aca6a436aa2b7748b9a2d01e8981acc60e92  $f" | sha256sum -c - && bash "$f" --install ERASE-EMMC)
```

**2.1.** 다운로드 중에는 브라우저를 닫지 마세요. 종료 안내가 나오면 `exit`를 입력합니다.

**2.2.** 약 20초 후 웹 브라우저에서 [화면](http://bann.local:8080/)을 새로고침하여 변경된 OS 설치 진행 상황을 확인하세요(실피드가 기존 OS에서 새로운 OS로 변경되었기 때문에 **반드시 새로고침**해야 진행 상황 확인이 됩니다). 응답이 없으면 잠시 후 다시 시도하거나 공유기에서 확인한 기기 IP 주소의 8080번 포트를 사용합니다.

**설치 진행 화면 예시**

새로고침한 시점에 따라 중간 단계부터 보일 수 있습니다. 아래 그림은 예시이므로 진행 상황은 [실피드의 설치 화면](http://bann.local:8080/)에서 확인하세요.

![설치 단계 1/8 예시. 설치 준비를 확인합니다.](https://raw.githubusercontent.com/BannAudio/bann-audio-streaming-releases/89490cd66525a6598fbe53b93865d824d8317523/sylphid1/images/net6-stage-01-check.jpg)

![설치 단계 4/8 예시. Ubuntu 시스템 기록이 47% 진행된 화면입니다.](https://raw.githubusercontent.com/BannAudio/bann-audio-streaming-releases/89490cd66525a6598fbe53b93865d824d8317523/sylphid1/images/net6-stage-04-write.jpg)

**2.3.** **8/8 설치 완료**가 표시된 뒤 전원을 껐다가 다시 켭니다. 기록 중이거나 오류가 표시되면 전원을 끄지 마세요.

![설치 단계 8/8 예시. 설치가 완료되었습니다.](https://raw.githubusercontent.com/BannAudio/bann-audio-streaming-releases/89490cd66525a6598fbe53b93865d824d8317523/sylphid1/images/net6-stage-08-done.jpg)

**2.4.** [sylphid.local](http://sylphid.local/), [bann.local](http://bann.local/), [bann.local:8080](http://bann.local:8080/) 중 하나를 열어 관리 화면을 확인하세요. 네트워크에서 이름이 겹치면 기기 IP 주소를 사용합니다.

**설치 도중 오류가 발생하면 전원을 끄지 마세요. 화면에 표시된 오류 메시지를 기록한 뒤 제조사에 문의하세요.**

### 3. 오디오 응용 프로그램 설치

**앞의 단계에서는 OS만 설치됩니다.** Bann Audio Stream Player와 MPD, Roon Bridge 등 오디오 응용 프로그램은 사용자가 직접 **"설치"** 버튼을 눌러서 수동으로 설치해야 합니다.

실피드를 인터넷에 연결한 뒤 [새 웹 관리 화면](http://sylphid.local/)을 엽니다. **부팅 시 자동 실행**에서 필요한 프로그램 옆의 **설치**를 누르고, 확인 창에서 **설치**를 한 번 더 누르세요.

![실피드1 OS 설치 직후 웹 관리 화면. 부팅 시 자동 실행 목록에 오디오 프로그램 5개가 미설치로 표시되고 각 항목 옆에 설치 버튼이 있습니다.](https://raw.githubusercontent.com/BannAudio/bann-audio-streaming-releases/20ffa9b7c3402512a0e7e8e9214521f5da09bcb8/sylphid1/images/net6-after-install.jpg)

- **Bann Audio Stream Player** — PC Stream Sender나 Simple Player에서 전송 방식으로 Stream Player를 사용할 때 설치하세요.
- **MPD** — UPnP/DLNA로 음악을 듣거나 인터넷 라디오를 사용할 때 설치하세요. 경량 MPD와 UPnP 재생 프로그램이 함께 설치됩니다.

설치가 끝나면 해당 프로그램이 바로 실행되고, 다음 부팅부터 자동으로 시작됩니다.

### 버전별 안내와 소스

1단계에서 표시된 버전의 변경 사항, 제공자 정보와 오픈소스 자료는 [실피드1 OS 릴리스 목록](https://github.com/BannAudio/bann-audio-streaming-releases/releases?q=sylphid1-os)에서 확인하세요.
