#!/bin/bash
# Sylphid 1 stable entry point. This file is pinned in the two public commands.
# Keep this protocol compatible with Ubuntu 16.04 and Python 3.5.
set -eu
export LC_ALL=C TMPDIR=/run PATH=/usr/sbin:/usr/bin:/sbin:/bin
umask 077
exec /usr/bin/python3 -IB - "$@" <<'PY'
import fcntl
import hashlib
import json
import os
import re
import stat
import subprocess as sp
import sys
import tempfile
from pathlib import Path

RUNTIME = Path('/run')
TICKET = RUNTIME / 's1-os-verified'
LOCK = RUNTIME / 's1-os-upgrade.lock'
BOOT = Path('/proc/sys/kernel/random/boot_id')
INDEX = 'https://raw.githubusercontent.com/BannAudio/bann-audio-streaming-releases/main/sylphid1/latest.json'
RELEASES = 'https://github.com/BannAudio/bann-audio-streaming-releases/releases/download/'
PASS = b'PASS RAM ONLY.'
LAST = 'RAM 검증을 마쳤습니다. 설치와 종료 없이 임시 파일을 정리합니다.'.encode('utf8')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def say(text):
    sys.stdout.buffer.write((text + '\n').encode('utf8'))
    sys.stdout.buffer.flush()


def fetch(url, dest, limit):
    code = sp.check_output([
        'curl', '-q', '-fsSL', '--proto', '=https', '--proto-redir', '=https',
        '--max-redirs', '6', '--connect-timeout', '15', '--max-time', '60',
        '--max-filesize', str(limit), '-o', str(dest), '-w', '%{http_code}', url])
    require(code == b'200' and 0 < dest.stat().st_size <= limit, '다운로드에 실패했습니다.')


def fields(pairs):
    require(len(pairs) == len(dict(pairs)), '배포 정보의 항목이 중복됩니다.')
    return dict(pairs)


def parse(data):
    obj = json.loads(data.decode('ascii'), object_pairs_hook=fields)
    msg = '실피드1 배포 정보를 확인할 수 없습니다.'
    require(isinstance(obj, dict) and set(obj) == {'format', 'tag', 'install_sha256'}, msg)
    tag, sha = obj['tag'], obj['install_sha256']
    require(obj['format'] == 'sylphid1-os-v1' and isinstance(tag, str) and
            re.fullmatch(r'sylphid1-os-[0-9]{8}-net[1-9][0-9]{0,7}', tag) and
            isinstance(sha, str) and re.fullmatch(r'[0-9a-f]{64}', sha), msg)
    return tag, sha


def ticket(boot, data):
    return hashlib.sha256(boot + b'\n' + data).hexdigest().encode('ascii') + b'\n' + data


def consume(boot):
    msg = '먼저 이 기기에서 1단계 다운로드 및 검증을 완료해 주세요.'
    require(TICKET.exists(), msg)
    info = TICKET.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_uid == 0 and
            not info.st_mode & 0o077 and info.st_size <= 4161, msg)
    saved = TICKET.read_bytes()
    TICKET.unlink()
    data = saved[65:]
    require(saved == ticket(boot, data), msg)
    return data


def verify(args):
    # Delay the two final success lines until the installer exits cleanly and
    # the verified build selection is committed to RAM.
    tail = []
    with sp.Popen(args, stdout=sp.PIPE) as child:
        for line in child.stdout:
            if tail or line.startswith(PASS):
                tail.append(line)
            else:
                sys.stdout.buffer.write(line)
                sys.stdout.buffer.flush()
        require(child.wait() == 0, '1단계에 실패했습니다. 설치하지 말고 반오디오에 문의하세요.')
    require(len(tail) == 2 and tail[-1].rstrip() == LAST, '검증 완료 메시지를 확인할 수 없습니다.')
    return b''.join(tail)


def run(install, work):
    boot = BOOT.read_bytes().strip()
    require(re.fullmatch(b'[0-9a-f-]{36}', boot), '부팅 정보를 확인할 수 없습니다.')
    manifest = work / 'selection'
    if install:
        # Never replace the verified selection with a newer one in step 2.
        data = consume(boot)
    else:
        if TICKET.exists() or TICKET.is_symlink():
            TICKET.unlink()
        fetch(INDEX, manifest, 4096)
        data = manifest.read_bytes()
    tag, digest = parse(data)
    say(('2단계 · 검증한 버전 설치 ' if install else '1단계 · 설치 파일 검증 ') + tag)
    base = RELEASES + tag
    script = work / 'install.sh'
    fetch(base + '/install.sh', script, 131072)
    require(hashlib.sha256(script.read_bytes()).hexdigest() == digest,
            '설치 프로그램의 SHA-256 검증에 실패했습니다. 설치를 중단합니다.')
    args = ['/bin/bash', str(script), base]
    if install:
        require(sp.call(args + ['--install', 'ERASE-EMMC']) == 0,
                '설치를 진행할 수 없습니다. 화면을 기록하고 반오디오에 문의하세요.')
    else:
        done = verify(args + ['--verify'])
        manifest.write_bytes(ticket(boot, data))
        manifest.chmod(0o600)
        os.replace(str(manifest), str(TICKET))
        sys.stdout.buffer.write(done)
        sys.stdout.buffer.flush()


def main():
    mode = sys.argv[1:]
    require(mode in (['--verify'], ['--install', 'ERASE-EMMC']), '안내된 명령 전체를 복사해 주세요.')
    require(os.geteuid() == 0 and not RUNTIME.is_symlink() and
            sp.check_output(['findmnt', '-no', 'FSTYPE', '/run']).strip() == b'tmpfs',
            '구형 실피드1의 웹 Bash에서 실행해 주세요.')
    with os.fdopen(os.open(str(LOCK), os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600), 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(not os.path.lexists('/run/initramfs'), '이미 설치 전환이 준비되어 있습니다.')
        with tempfile.TemporaryDirectory(prefix='s1-upgrade.', dir=str(RUNTIME)) as tmp:
            run(mode[0] == '--install', Path(tmp))


try:
    main()
except (Exception, KeyboardInterrupt) as exc:
    message = ('다른 설치 작업이 진행 중입니다.' if isinstance(exc, BlockingIOError)
               else str(exc) if type(exc) is ValueError else '다운로드 또는 검증에 실패했습니다.')
    say('STOP · ' + message + ' 문제가 계속되면 반오디오에 문의하세요.')
    sys.exit(1)
PY
