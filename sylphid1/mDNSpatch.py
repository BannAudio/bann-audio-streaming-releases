#!/usr/bin/python3 -IB
"""Bann Audio Sylphid 1 · 유선 LAN의 bann.local 주소 응답 패치"""
import fcntl
from hashlib import sha256
from ipaddress import ip_address
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import tempfile
import time

WEB = Path("/usr/local/lib/sylphid-web")
BACKUPS = Path("/var/backups")
MODEL = Path("/proc/device-tree/model")
SERVICE = "sylphid-bann-alias.service"
UNIT = Path("/etc/systemd/system") / SERVICE
UNIT_HASH = "8246dc31448927bb5b5a81919d4ef7f5b7a90effaad32e5b53f34cd6cc0f787d"
BEFORE = "d7dab1481f370b471ab6d7ec973bc9f36f41e7e8e030de844b871883ed261b7c"
AFTER = "c7d6e979f55fda35e415209f4985e007e5ecb788f610a18e7a2522629f85d704"


class Stop(Exception):
    pass


def trusted(path, directory=False):
    st = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    if not kind(st.st_mode) or st.st_uid or st.st_mode & 0o022 or path.resolve() != path:
        raise Stop("파일 경로 또는 권한을 확인해 주세요.")


def identify():
    if b"ARTIK710" not in MODEL.read_bytes():
        raise Stop("실피드1 전용 패치입니다.")
    trusted(WEB, True)
    conf = WEB / "device.conf"
    trusted(conf)
    settings = set(conf.read_text("utf8").splitlines())
    if not {"SYLPHID1_LEGACY_WEB=1", "SYLPHID_WEB_LOGIN=artik"} <= settings:
        raise Stop("지원하는 실피드1 OS가 아닙니다.")
    trusted(UNIT)
    if sha256(UNIT.read_bytes()).hexdigest() != UNIT_HASH:
        raise Stop("주소 서비스 구성이 다릅니다.")


def patch(original):
    digest = sha256(original).hexdigest()
    if digest == AFTER:
        return original
    if digest != BEFORE:
        raise Stop("설치된 주소 응답 파일의 버전이 다릅니다. 변경하지 않았습니다.")
    result = original.replace(b"NO_REVERSE = 16", b"PROTO_UNSPEC = -1\nNO_REVERSE = 16")
    result = result.replace(b"0 if ip.version == 4 else 1, ", b"")
    result = result.replace(b"for index, protocol, ip in records:", (
        b"# AddAddress infers A or AAAA from ip. The protocol argument selects the\n"
        b"        # query transport, so publish both record types on both mDNS transports.\n"
        b"        for index, ip in records:"))
    result = result.replace(b"index, protocol, NO_REVERSE", b"index, PROTO_UNSPEC, NO_REVERSE")
    if sha256(result).hexdigest() != AFTER:
        raise Stop("수정 파일 검증에 실패했습니다.")
    compile(result, "bann_alias.py", "exec")
    return result


def replace(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fchmod(f.fileno(), 0o644)
            os.fsync(f.fileno())
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)
    if path.read_bytes() != data:
        raise Stop("기록한 파일의 내용이 다릅니다.")


def query(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True, timeout=12).stdout


def running():
    try:
        query("/usr/bin/systemctl", "is-active", "--quiet", SERVICE)
    except subprocess.CalledProcessError:
        raise Stop("bann.local 서비스가 실행 중인지 확인해 주세요.") from None


def restart():
    query("/usr/bin/systemctl", "restart", SERVICE)


def verify():
    running()
    links = json.loads(query("/usr/sbin/ip", "-j", "address", "show", "up"))
    local = {ip_address(item["local"]) for link in links
             if link["ifname"].startswith("e") and "LOWER_UP" in link["flags"]
             for item in link.get("addr_info", [])}
    family = "ahostsv4" if any(ip.version == 4 for ip in local) else "ahostsv6"
    answers = query("/usr/bin/getent", family, "bann.local")
    found = {ip_address(line.split()[0].split("%")[0]) for line in answers.splitlines() if line.strip()}
    if not found or not found <= local:
        raise Stop("bann.local 주소가 이 기기와 일치하지 않습니다.")
    running()


def apply(check_only):
    path = WEB / "bann_alias.py"
    trusted(path)
    original = path.read_bytes()
    result = patch(original)
    if original == result:
        if check_only:
            verify()
        print("[적용 완료] mDNS 패치가 이미 적용되어 있습니다. 변경하지 않았습니다.")
        return
    if check_only:
        print("[확인 완료] mDNS 패치를 적용할 수 있습니다. 변경하지 않았습니다.")
        return
    running()
    trusted(BACKUPS, True)
    backup = Path(tempfile.mkdtemp(prefix="sylphid-mdns-", dir=BACKUPS)) / path.name
    replace(backup, original)
    print("원본 백업", backup, flush=True)
    print("bann.local 응답을 확인합니다. 완료 메시지가 나올 때까지 기다려 주세요.", flush=True)
    if path.read_bytes() != original:
        raise Stop("다른 작업이 파일을 변경하여 중단했습니다.")
    try:
        replace(path, result)
        restart()
        time.sleep(4)
        verify()
    except BaseException as failure:
        try:
            replace(path, original)
            restart()
        except Exception as error:
            raise Stop("자동 복구를 확인하지 못했습니다. 원본 백업 경로를 반오디오에 알려 주세요.") from error
        raise Stop("적용을 마치지 못해 원본 파일을 복원했습니다.") from failure
    print("[적용 완료] 실피드1 mDNS 패치를 적용했습니다. 재부팅은 필요 없습니다.", flush=True)


def main():
    if sys.argv[1:] not in ([], ["--check"]) or not sys.flags.isolated:
        raise Stop("안내받은 명령 전체를 복사해 주세요.")
    check_only = sys.argv[1:] == ["--check"]
    if not check_only and os.geteuid() != 0:
        raise Stop("관리자 권한이 필요합니다.")
    identify()
    fd = os.open(WEB, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        # If the terminal closes, interrupt once and finish rollback before exiting.
        def interrupt(signum, frame):
            signal.signal(signum, signal.SIG_IGN)
            raise KeyboardInterrupt
        previous = {sig: signal.signal(sig, interrupt) for sig in (signal.SIGHUP, signal.SIGTERM)}
        try:
            apply(check_only)
        finally:
            for sig, handler in previous.items():
                signal.signal(sig, handler)
    finally:
        os.close(fd)


if __name__ == "__main__":
    try:
        main()
    except (Exception, KeyboardInterrupt) as error:
        message = (str(error) if isinstance(error, Stop) else
                   "패치가 실행 중입니다." if isinstance(error, BlockingIOError) else
                   "기기와 패치 버전을 확인해 주세요. [" + type(error).__name__ + "]")
        print("[확인 필요]", message, "문제가 계속되면 이 화면을 반오디오에 보내 주세요.", file=sys.stderr)
        sys.exit(1)
    if not sys.argv[1:] and sys.stdin.isatty() and sys.stdout.isatty():
        try:
            input("확인 후 Enter를 누르세요. 관리 화면으로 돌아가려면 다음 줄에 exit를 입력하세요. ")
        except (EOFError, KeyboardInterrupt):
            pass
