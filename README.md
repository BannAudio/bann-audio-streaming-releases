# Bann Audio Streaming
Bann Audio Stream Sender와 Stream Player의 공식 배포 저장소입니다. 설치 파일과 변경 사항은 GitHub Releases에서 제공합니다.

## Windows용 프로그램

[Bann Audio Stream Sender 설치 및 사용 안내](stream-sender/) · [Windows MSI 다운로드](https://github.com/BannAudio/bann-audio-streaming-releases/releases/download/stream-sender-1.2.0/BannAudioStreamSender-1.2.0-x86.msi)

## 구형 실피드1 OS 업그레이드

[Linux OS 업그레이드 패키지 설치 방법](sylphid1/) · [2027-01-02 릴리즈 · net9](https://github.com/BannAudio/bann-audio-streaming-releases/releases/tag/sylphid1-os-20270102-net9)

OS가 업데이트되어도 **1단계 검증과 2단계 설치 명령은 바뀌지 않습니다.** 1단계에서 최신 버전을 검사하고, 2단계에서는 검증한 버전만 설치합니다.

새 OS 설치 후 유선 LAN에서 [bann.local](http://bann.local/) 또는 [bann.local:8080](http://bann.local:8080/)을 통해 관리 화면을 열 때 실피드1이 일부 주소 조회에 응답하지 않던 문제를 수정했습니다. 경량 MPD와 UPnP 설치 개선 사항도 포함합니다.

**이미 새 OS를 설치한 기기에는 OS 설치 명령을 다시 실행하지 마세요.** 기존 설정과 데이터가 삭제됩니다. 접속에 문제가 있으면 [sylphid.local](http://sylphid.local/) 또는 공유기에서 확인한 기기 IP 주소로 접속해 주세요.
