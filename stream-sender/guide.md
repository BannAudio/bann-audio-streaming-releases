# Bann Audio Stream Sender 간단 사용 설명서

[Windows용 MSI 다운로드 · 1.2.0](https://github.com/BannAudio/bann-audio-streaming-releases/releases/download/stream-sender-1.2.0/BannAudioStreamSender-1.2.0-x86.msi) · [설치 파일 확인 방법](README.md#설치-파일-확인)

PC에서 음악이나 영상을 재생하면 Windows 기본 출력으로 나오는 소리가 실피드 등 네트워크 오디오 기기로 전송됩니다. **알림음도 함께 전송되므로** 음악을 들을 때는 PC 알림을 잠시 꺼 두세요.

> 실시간 오디오를 안정적으로 전송하려면 Windows 기본 출력 장치의 오디오 형식을 **16비트, 44.1 kHz(44,100 Hz)** 또는 **16비트, 48 kHz(48,000 Hz)**로 설정하는 것을 권장합니다.
>
> [Microsoft 지원 문서](https://support.microsoft.com/ko-kr/windows/hardware/audio/fix-distorted-or-crackling-audio-in-windows)에서 사용 중인 Windows 버전(11 또는 10)을 선택한 뒤 **해결 방법 2. 기본 오디오 형식 변경**을 참고하세요.

**일반 탭에서 전송 방식 선택하기** · [Stream Player](#stream-player) · [UPnP](#upnp) · [Roon](#roon)

## Windows에 설치하기

### 1. 설치 마법사 시작

Windows 10 또는 11에서 위 링크로 내려받은 `BannAudioStreamSender-1.2.0-x86.msi`를 두 번 클릭합니다. 설치 마법사가 열리면 **다음**을 누르세요.

![Bann Audio Stream Sender 설치 마법사 시작 화면. 오른쪽 아래에 다음 버튼이 있습니다.](images/install-welcome.jpg)

### 2. 설치 폴더와 사용자 선택

기본 폴더를 그대로 사용하거나 **찾아보기**로 설치 위치를 선택합니다. 이 PC의 모든 사용자가 쓸 경우 **모든 사람**, 현재 Windows 계정에서만 쓸 경우 **자신만**을 선택하고 **다음**을 누르세요.

![설치 폴더 선택 화면. 폴더 경로 아래에서 모든 사람과 자신만 중 하나를 선택합니다.](images/install-folder.jpg)

### 3. 설치 확인

**설치 확인** 화면에서 **다음**을 누르면 설치가 시작됩니다. 폴더나 사용자 범위를 바꾸려면 **뒤로**를 누르세요.

![설치 확인 화면. 아래쪽에 뒤로, 다음, 취소 버튼이 있습니다.](images/install-confirm.jpg)

설치가 끝나면 **닫기**를 누르고 Windows 시작 메뉴에서 **Bann Audio Stream Sender**를 실행하세요.

## 실피드로 처음 듣기

아래 세 화면은 **일반** 탭에서 전송 방식을 바꿔 가며 검색한 결과입니다. PC 이름과 IP 주소, 장치 식별번호는 가렸습니다. 장치 목록과 설정값은 사용 환경에 따라 달라집니다.

### Stream Player

1. **기기를 준비합니다.** PC와 실피드를 같은 공유기에 연결합니다. 실피드에 USB DAC를 연결하고 앰프의 볼륨을 낮춥니다.
2. **실피드에서 수신 프로그램을 켭니다.** 실피드 웹 관리 화면에서 **Bann Audio Stream Player**가 실행 중인지 확인합니다. 설치 버튼이 보이면 먼저 설치합니다.
3. **PC에서 전송 방식을 선택합니다.** Stream Sender의 **일반 → 재생 장치 연결 → 전송 방식**에서 **Stream Player**를 선택합니다.
4. **재생할 실피드를 선택합니다.** 목록에서 실피드의 이름과 IP 주소를 확인하고 **연결**을 누릅니다.
5. **음악을 재생합니다.** PC의 음악 앱이나 웹 브라우저에서 재생을 시작하고 앰프 볼륨을 천천히 올립니다. 곡 선택과 일시 정지는 음악을 재생하는 앱에서 합니다.

![일반 탭에서 Stream Player를 선택한 화면. 등록된 기기 sylphid2가 선택되어 있고 아래에 Stream Player 볼륨과 버퍼링 시간이 보입니다.](images/general-stream-player.jpg)

전송을 끝내거나 다른 기기로 바꾸려면 Stream Sender에서 **중지**를 누르세요. 음악 앱에서 일시 정지만 하면 연결은 유지됩니다.

## 다른 전송 방식으로 듣기

같은 기기가 여러 방식을 지원하면 **전송 방식**을 먼저 선택한 뒤 장치 이름 옆의 방식과 IP 주소를 확인하세요.

### UPnP

1. 실피드의 MPD·UPnP 서비스를 실행하거나 실시간 FLAC을 지원하는 UPnP/DLNA 재생기를 켭니다. 다른 곡이 재생 또는 일시 정지 중이면 먼저 기존 앱에서 정지하세요.
2. **일반** 탭에서 **UPnP**를 선택합니다. **재생할 장치** 목록에서 기기를 선택한 뒤 **연결**을 누르세요.

![일반 탭에서 UPnP를 선택한 화면. 실피드 두 대가 검색되고 직전 연결 기기인 sylphid2가 맨 위에 표시됩니다.](images/general-upnp.jpg)

### Roon

1. Roon Server를 실행하고 Stream Sender의 **일반** 탭에서 **Roon**을 선택합니다.
2. 처음 사용할 때는 Roon 앱의 **설정 → 확장 기능**에서 **Bann Audio Stream Sender**를 활성화한 뒤 Stream Sender에서 **다시 검색**을 누르세요.
3. **Roon Server**를 확인하고 실피드에 연결된 **재생 영역**을 선택한 뒤 **연결**을 누르세요. 아래 예시에서는 **HQ Sylphid**를 선택했습니다.

> **소리 반복 방지** · PC 소리가 Roon을 거쳐 같은 PC의 기본 출력으로 돌아오면 소리가 반복됩니다. 이 PC의 **System Output**은 선택하지 마세요.

![일반 탭에서 Roon을 선택한 화면. Roon Server 아래의 재생 영역 두 개 중 HQ Sylphid가 선택되어 있습니다.](images/general-roon.jpg)

## 소리가 제대로 나오지 않을 때

| 증상 | 확인할 사항 |
| --- | --- |
| 기기가 목록에 없습니다. | 기기의 전원과 수신 프로그램을 확인하고 **다시 검색**을 누르세요. PC와 기기가 같은 네트워크에 있어야 합니다. |
| 연결됐는데 소리가 안 납니다. | Windows **설정 → 시스템 → 소리**에서 기본 출력 장치를 확인하고 음악 앱에서도 같은 장치를 선택하세요. 출력 장치를 바꿨다면 Stream Sender에서 **중지 → 연결**을 누르세요. |
| 특정 프로그램에서 재생하면 소리가 전송되지 않거나 전송이 끊깁니다. | 다른 프로그램이 Windows 기본 출력 장치를 **WASAPI 독점 모드(Exclusive)**로 사용하면 Stream Sender가 소리를 캡처할 수 없습니다. 해당 프로그램에서 재생을 멈추고 오디오 출력 설정을 **WASAPI 공유 모드(Shared)**로 바꾼 뒤 다시 재생하세요. 전송이 끊겼다면 Stream Sender에서 다시 연결하세요. |
| Stream Player에서 소리가 끊깁니다. | **버퍼링 시간**을 기본값 55 ms에서 한 단계씩 늘려 보세요. 값을 늘리면 소리가 영상보다 늦게 들릴 수 있습니다. |
| 볼륨 표시만 바뀝니다. | **Stream Player 볼륨**은 연결한 장치의 하드웨어 볼륨을 조절합니다. 실제 음량이 바뀌지 않으면 DAC나 앰프에서 조절하세요. |
| Roon 재생 영역이 없습니다. | Roon 앱의 **설정 → 오디오**에서 사용할 출력 장치를 활성화한 뒤 다시 검색하세요. |
