# Bann Audio Stream Sender

Windows PC에서 재생하는 소리를 실피드와 같은 네트워크의 오디오 기기로 전송합니다. 반오디오 자체 개발 고속 스트림 프로토콜과 UPnP/DLNA, Roon(서버)을 지원합니다.

**[Windows용 MSI 다운로드 · 1.2.0](https://github.com/BannAudio/bann-audio-streaming-releases/releases/download/stream-sender-1.2.0/BannAudioStreamSender-1.2.0-x86.msi)**　[릴리스 정보](https://github.com/BannAudio/bann-audio-streaming-releases/releases/tag/stream-sender-1.2.0)　[SHA-256 확인 파일](https://github.com/BannAudio/bann-audio-streaming-releases/releases/download/stream-sender-1.2.0/SHA256SUMS)

**[간단 사용 설명서](guide.md)** · 실피드 연결부터 UPnP·Roon 설정, 소리가 나지 않거나 끊길 때 확인할 사항까지

## Windows 설치 및 첫 연결

1. 위에서 MSI를 내려받아 [디지털 서명과 SHA-256을 확인](#설치-파일-확인)한 뒤 Windows 10 또는 11에서 실행합니다. 32비트(x86) 프로그램이며 64비트 Windows에서도 사용할 수 있습니다. .NET 10 런타임을 포함합니다.
2. 시작 메뉴에서 **Bann Audio Stream Sender**를 실행하고 **일반** 탭에서 전송 방식을 선택합니다.
3. 목록에서 원하는 장치를 선택하고 **연결**을 누릅니다. 전송을 끝내거나 방식을 바꿀 때는 **중지**를 누릅니다.

| 전송 방식 | 재생 대상 |
| --- | --- |
| Stream Player | Bann Audio Stream Player가 설치된 실피드 등 |
| UPnP | HTTP 실시간 FLAC 스트림을 재생할 수 있는 UPnP AV 기기 |
| Roon | Roon Server에 등록된 재생 영역. 처음에는 Roon 설정의 확장 기능에서 Bann Audio Stream Sender를 활성화하세요. |

Windows 기본 출력의 소리가 알림음까지 함께 전송됩니다. 독점 모드로 재생하는 앱은 공유 모드로 전환하세요. Roon에서는 소리가 반복되지 않도록 PC 기본 출력과 다른 재생 영역을 선택하세요.

## 설치 파일 확인

MSI 설치 파일과 설치되는 EXE 모두 **반오디오 주식회사**가 디지털 서명했습니다. 내려받은 MSI를 마우스 오른쪽 버튼으로 클릭하고 **속성 → 디지털 서명 → 자세히**에서 서명자와 서명의 유효 여부를 확인하세요.

다운로드 폴더에서 PowerShell을 열고 다음 명령으로 계산한 값이 위의 `SHA256SUMS`와 일치하는지 확인하세요.

```powershell
Get-FileHash -Algorithm SHA256 .\BannAudioStreamSender-1.2.0-x86.msi
```

제거하려면 Windows 설정의 설치된 앱 목록에서 **Bann Audio Stream Sender**를 선택하세요. 프로그램 버전과 오픈소스 라이선스는 **정보** 탭에서 볼 수 있습니다.
