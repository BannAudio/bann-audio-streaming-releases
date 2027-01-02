#!/usr/bin/python3 -IB
"""Bann Audio Sylphid 1 · 경량 MPD와 UPnP 설치 복구"""
import fcntl
from hashlib import sha256
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import time

WEB = Path("/usr/local/lib/sylphid-web")
RUNTIME = Path("/run/sylphid-web-boot")
BACKUPS = Path("/var/backups")
HELPERS = {
    "app_install.py": "43f04587dcf272f497d808efbc7df95c351ac27aef6433d3c8ac72394a32ad69",
    "boot_settings.py": "e00cd407e950f428177ccdbf0b53d331ce74dd1ecd50dfe48b73633d3bc76707",
}

# Exact pre- and post-images, with edits in original line coordinates.
PATCHES = {
    "github_packages.py": (
        "6a1c3c0d542ba6027ab7746fd3e209b84f169fbafe0b2a012ae850c7b0b7c0a9",
        "dbfb3c88c2820908de3f4d71f2fe0450faf841dba70edef6e82c9942e12898c9",
        [
            (209, 215, (
                'def _fields(text):\n'
                '    # Debian control records may fold a long Depends line.\n'
                '    return dict(re.findall(r"^([A-Za-z-]+): (.*)$", re.sub(r"\\n[ \\t]+", " ", text), re.M))\n'
                '\n'
                '\n'
                'def _dependencies(record):\n'
                '    for field in ("Pre-Depends", "Depends"):\n'
                '        for option in re.split(r"[,|]", record.get(field, "")):\n'
                '            name = re.match(r"\\s*([a-z0-9][a-z0-9+.-]*)", option)\n'
                '            if name:\n'
                '                yield name[1]\n'
                '\n'
                '\n'
                'def _source(record):\n'
                '    source = record.get("Source", record["Package"]).split()\n'
                '    return source[0], source[1].strip("()") if len(source) > 1 else record["Version"]\n'
                '\n'
                '\n'
                'def _check_upgrades(paths, packages, upgrades, run):\n'
                '    """Limit changes to installed packages to the libraries required by our verified .debs."""\n'
                '    if any(not (p.startswith("lib") or p == "curl") for p in upgrades):\n'
                '        raise InstallError("dependencies")\n'
                "    # Read exactly the versions in APT's plan, not the newest version in another suite.\n"
                '    specs = [name + "=" + version for name, version in packages.items()]\n'
                '    metadata = run("/usr/bin/apt-cache", "show", *specs)\n'
                '    records = {}\n'
                '    for block in metadata.split("\\n\\n"):\n'
                '        fields = _fields(block)\n'
                '        name = fields.get("Package")\n'
                '        if (name in packages and fields.get("Version") == packages[name]\n'
                '                and fields.get("Architecture") in ("arm64", "all") and fields.get("Filename")):\n'
                '            records[name] = fields\n'
                '    if records.keys() != packages.keys():\n'
                '        raise InstallError("dependencies")\n'
                '    needed = set()\n'
                '    pending = [name for path in paths for name in _dependencies(_fields(run("/usr/bin/dpkg-deb", "-f", path)))]\n'
                '    while pending:\n'
                '        name = pending.pop()\n'
                '        if name in records and name not in needed:\n'
                '            needed.add(name)\n'
                '            pending.extend(_dependencies(records[name]))\n'
                '    # Ubuntu may update the curl command and libcurl4t64 together when adding\n'
                '    # libcurl3t64-gnutls. Match both the source package AND its version.\n'
                '    sources = {_source(records[p]) for p in needed if p.startswith("libcurl")}\n'
                '    for name, old in upgrades.items():\n'
                '        record = records[name]\n'
                '        curl_peer = ((name == "curl" or name.startswith("libcurl")) and\n'
                '                     _source(record)[0] == "curl" and _source(record) in sources)\n'
                '        if (record.get("Essential") == "yes" or not\n'
                '                (name in needed and name.startswith("lib") or curl_peer)):\n'
                '            raise InstallError("dependencies")\n'
                '        try:\n'
                '            run("/usr/bin/dpkg", "--compare-versions", old, "lt", packages[name])\n'
                '        except subprocess.CalledProcessError as exc:\n'
                '            raise InstallError("dependencies") from exc\n'
                '\n'
                '\n'
                'def _check_plan(plan, paths, entries, previous, run):\n'
            )),
            (216, 216, (
                '    packages, upgrades = {}, {}\n'
            )),
            (218, 219, (
                '            raise InstallError("dependencies")\n'
            )),
            (222, 223, (
                '        if len(parts) < 3 or (parts[2].startswith("[") and len(parts) < 4):\n'
            )),
            (226, 228, (
                ''
            )),
            (229, 230, (
                '            if (upgrading != (package in previous) or len(parts) < 4 or package in local or\n'
                '                    (upgrading and parts[2] != "[" + previous[package] + "]")):\n'
            )),
            (236, 236, (
                '        else:\n'
                '            version = parts[3 if upgrading else 2]\n'
                '            if (not re.fullmatch(r"[a-z0-9][a-z0-9+.-]*(?::(?:arm64|all))?", parts[1])\n'
                '                    or not re.fullmatch(r"\\([0-9][a-zA-Z0-9.+:~_-]*\\)?", version)\n'
                '                    or (upgrading and version.endswith(")"))\n'
                '                    or " local-deb " in line or package in packages):\n'
                '                raise InstallError("dependencies")\n'
                '            packages[package] = version[1:].rstrip(")")\n'
                '            if upgrading:\n'
                '                if not re.fullmatch(r"\\[[0-9][a-zA-Z0-9.+:~_-]*\\]", parts[2]):\n'
                '                    raise InstallError("dependencies")\n'
                '                upgrades[package] = parts[2][1:-1]\n'
            )),
            (238, 238, (
                '    if upgrades:\n'
                '        _check_upgrades(paths, packages, upgrades, run)\n'
                '    return bool(upgrades)\n'
                '\n'
                '\n'
                'def install_files(paths, entries, run, *, previous=None, ready=None):\n'
                '    apt = ["/usr/bin/apt-get", "--no-install-recommends", "--no-remove",\n'
                '           "-o", "Dpkg::Options::=--force-confold"]\n'
                '    plan = run(*apt, "--simulate", "install", *paths)\n'
                '    upgrades = _check_plan(plan, paths, entries, previous or {}, run)\n'
                '    if previous or upgrades:\n'
                '        run(*apt, "--download-only", "-y", "install", *paths, timeout=55)\n'
                '        if upgrades:\n'
                '            # Do not accept a different package transaction after downloading.\n'
                '            def changes(text):\n'
                '                return [s for s in text.splitlines() if s.startswith(("Inst ", "Remv ", "Purg "))]\n'
                '            if changes(run(*apt, "--simulate", "install", *paths)) != changes(plan):\n'
                '                raise InstallError("changed")\n'
            )),
            (239, 241, (
                ''
            )),
            (242, 243, (
                ''
            )),
            (340, 342, (
                '    """Refresh missing or stale indexes so retries don\'t fetch superseded libraries."""\n'
                '    if (not any(directory.glob("*_Packages*")) or\n'
                '            time.time() - directory.stat().st_mtime > 86400):\n'
            )),
        ]),
    "boot.js": (
        "d5eed9075b52ad66be36d9d11b405c55f291433097b0a0bd5e559e493fa6835a",
        "c5a64a4c5a7f32209ba5d16435b70c26470f3800d1f6379fbdb2477c2f2cff77",
        [
            (114, 115, (
                '// The Bash installer can finish without this page seeing a single progress event.\n'
                '// Remember only the acknowledged job timestamp, never a Bash credential.\n'
                'const mpdSuccess = "경량 MPD와 UPnP 설치에 성공했습니다.";\n'
                'let confirmedJob;\n'
                'function confirmMpdResult(job) {\n'
                '  if (!Number.isFinite(job.at) || document.querySelector("dialog[open]")) return;\n'
                '  const key = "sylphid-mpd-confirmed";\n'
                '  const id = String(job.at);\n'
                '  if (confirmedJob === id) return;\n'
                '  try { if (localStorage.getItem(key) === id) return; } catch { /* Storage is optional. */ }\n'
                '  notice(mpdSuccess);\n'
                '  const result = document.createElement("dialog");\n'
                '  result.id = "mpd-result";\n'
                '  result.setAttribute("aria-labelledby", "mpd-result-title");\n'
                '  const title = document.createElement("h2");\n'
                '  title.id = "mpd-result-title";\n'
                '  title.textContent = "설치 완료";\n'
                '  const text = document.createElement("p");\n'
                '  text.textContent = mpdSuccess;\n'
                '  const footer = document.createElement("footer");\n'
                '  const ok = document.createElement("button");\n'
                '  ok.type = "button";\n'
                '  ok.textContent = "확인";\n'
                '  ok.addEventListener("click", () => result.close());\n'
                '  result.addEventListener("close", () => {\n'
                '    confirmedJob = id;\n'
                '    try { localStorage.setItem(key, id); } catch { /* Keep the in-page acknowledgement. */ }\n'
                '    result.remove();\n'
                '  });\n'
                '  footer.append(ok);\n'
                '  result.append(title, text, footer);\n'
                '  document.body.append(result);\n'
                '  result.showModal();\n'
                '}\n'
                '\n'
                'function showJob(job, activity) {\n'
            )),
            (122, 122, (
                '  const mpdDone = job.app === "mpd" && job.phase === "done" && !job.error &&\n'
                '    saved.mpd === "on" && activity?.mpd === "active";\n'
            )),
            (131, 132, (
                '  else if (mpdDone && wasInstalling) notice(mpdSuccess);\n'
                '  else if (job.app === "mpd" && job.phase === "done" && wasInstalling) notice(problems.settings, true);\n'
                '  else if (job.app !== "mpd" && job.phase === "done" && wasInstalling && saved[job.app] === "on") {\n'
            )),
            (134, 135, (
                '  const terminal = document.getElementById("bash-window");\n'
                '  if (terminal && !terminal.hidden) return;\n'
                '  if (!terminal && wasInstalling && fromGitHub(job.app) && ["done", "removed", "updated"].includes(job.phase)) {\n'
            )),
            (138, 138, (
                '    return;\n'
            )),
            (139, 139, (
                '  if (mpdDone) confirmMpdResult(job);\n'
            )),
            (140, 140, (
                '\n'
                '// keys.js reactivates the main page after both "exit" and a terminal disconnect.\n'
                '// The iframe may already have been removed when its final message is delivered.\n'
                'const management = document.querySelector("main");\n'
                'new MutationObserver(() => {\n'
                '  if (!management.inert && !busy) refresh();\n'
                '}).observe(management, {attributeFilter: ["inert"]});\n'
            )),
            (302, 303, (
                '  showJob(data.installation, data.activity);\n'
            )),
        ]),
}
NET6_BOOT = (
        "9e03e115373bd384398442ed1b4b7b43d4c3b22d1e8ad688b7e1fbe4604bddc8",
        "d5eed9075b52ad66be36d9d11b405c55f291433097b0a0bd5e559e493fa6835a",
        [
            (42, 42, (
                '  dependencies: "필요한 구성 요소 외에 다른 프로그램도 변경될 수 있어 중단했습니다. 이 화면을 제조사에 보내 주세요.",\n'
            )),
            (165, 166, (
                '        (app === "player" ? "페어링과 출력 설정을 유지합니다." : "음원과 DSD 설정을 유지합니다.") +\n'
                '        "\\n필요한 경우 관련 시스템 라이브러리도 업데이트합니다."\n'
            )),
            (168, 169, (
                '        "Stream Player " + info.version + "을") + " 내려받아 설치합니다.\\n필요한 경우 관련 시스템 라이브러리도 업데이트합니다."\n'
            )),
        ])
# End of patches

NET7 = "1bbcae9cdaf6933ff13cbfd597552cd13729e5374d8a3e29476ef09dd8ee1506"


class Stop(Exception):
    pass


def check_path(path, *, folder=False):
    info = path.lstat()
    kind = stat.S_ISDIR if folder else stat.S_ISREG
    if (not kind(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022
            or path.resolve() != path):
        raise Stop("permissions")


def patched(data, edits):
    lines = data.decode("utf-8").splitlines(keepends=True)
    for first, last, text in reversed(edits):
        lines[first:last] = [text]
    return "".join(lines).encode("utf-8")


def prepare():
    check_path(WEB, folder=True)
    for name, digest in HELPERS.items():
        check_path(WEB / name)
        if sha256((WEB / name).read_bytes()).hexdigest() != digest:
            raise Stop("version")
    changes = {}
    for name, (before, after, edits) in PATCHES.items():
        path = WEB / name
        check_path(path)
        original = path.read_bytes()
        digest = sha256(original).hexdigest()
        if digest == after:
            continue
        source = original
        if name == "boot.js" and digest == NET6_BOOT[0]:
            source = patched(original, NET6_BOOT[2])
            digest = sha256(source).hexdigest()
            if digest != NET6_BOOT[1]:
                raise Stop("integrity")
        if name == "github_packages.py" and digest == NET7:
            # Both net7 and net6 repaired by the first tool have this exact file.
            result = original.replace(b'        apt.append("--no-download")\n', b"", 1)
        elif digest == before:
            result = patched(source, edits)
        else:
            raise Stop("version")
        if sha256(result).hexdigest() != after:
            raise Stop("integrity")
        if path.suffix == ".py":
            compile(result, str(path), "exec")
        changes[path] = (original, result)
    return changes


def replace(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        tmp = Path(file.name)
        try:
            file.write(data)
            file.flush()
            os.fchmod(file.fileno(), 0o644)
            os.fsync(file.fileno())
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def apply(changes):
    if not changes:
        return
    check_path(BACKUPS, folder=True)
    backup = Path(tempfile.mkdtemp(prefix="sylphid-mpd-", dir=BACKUPS))
    for path, (original, _) in changes.items():
        replace(backup / path.name, original)
    print("웹 설치기 원본 보관 경로", backup, flush=True)
    written = []
    try:
        for path, (original, result) in changes.items():
            if path.read_bytes() != original:
                raise Stop("changed")
            replace(path, result)
            written.append(path)
        if prepare():
            raise Stop("integrity")
    except BaseException:
        for path in reversed(written):
            replace(path, changes[path][0])
        raise
    print("웹 설치기 수정 완료", flush=True)


def request(boot, body, expected):
    code, info = boot.handle({"install": {"app": "mpd", **body}})
    if code != expected:
        raise Stop(info.get("error", "install"))
    return info


def start(boot, changes, install):
    app = boot.app_install
    gh = app.github_packages
    if gh.board() != "sylphid1" or app.RUNTIME != RUNTIME:
        raise Stop("platform")
    if app.status().get("phase") in app.ACTIVE or (RUNTIME / "approved.json").exists():
        raise Stop("busy")
    def query(*args):
        return subprocess.run(args, check=True, text=True, capture_output=True, timeout=20,
                              env={**os.environ, "LC_ALL": "C"}).stdout.strip()
    versions = [gh.installed(n, query) for n in gh.PACKAGES["mpd"]]
    if any(versions):
        gh.target("mpd", app.run)  # Reject partial, unmanaged or locally overridden installations.
    else:
        units = gh.units("mpd", app.run)
        states, _ = boot.unit_states({"mpd": units})
        if any(states.get(name) != "missing" for name in units):
            raise Stop("unmanaged")
    if not install:
        print("실피드1 호환 확인 완료. 변경 사항이 없습니다.")
        return False
    apply(changes)
    if any(versions):
        print("경량 MPD와 UPnP가 이미 설치되어 있습니다. 기존 설정과 실행 상태를 유지합니다.")
        return False
    print("경량 MPD 배포 정보 확인 중", flush=True)
    release, _ = gh.catalog("mpd")
    info = request(boot, {"version": release}, 200)
    # The regular systemd installer loads the updated module in a fresh process.
    request(boot, {"nonce": info["nonce"], "accepted": True}, 202)
    return True


def wait_for_job(app):
    deadline = time.monotonic() + 245
    last = None
    while time.monotonic() < deadline:
        job = app.status()
        phase = job.get("phase")
        if job.get("app") != "mpd":
            raise Stop("changed")
        if phase == "done":
            if job.get("error"):
                raise Stop(job["error"])
            app.github_packages.target("mpd", app.run)
            print("\n[설치 완료] 경량 MPD와 UPnP 설치에 성공했습니다.", flush=True)
            return
        if phase not in ("queued", "download", "install"):
            raise Stop(job.get("error") or "install")
        if last != phase:
            print({"queued": "설치 준비 중", "download": "다운로드 및 검사 중",
                   "install": "필요한 라이브러리와 경량 MPD 설치 중"}[phase], flush=True)
            last = phase
        time.sleep(1)
    raise Stop("timeout")


def main():
    if sys.argv[1:] not in (["--install"], ["--check"]) or os.geteuid() != 0 or not sys.flags.isolated:
        raise Stop("usage")
    check_path(RUNTIME, folder=True)
    with (RUNTIME / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        changes = prepare()
        sys.path.insert(0, str(WEB))
        import boot_settings as boot
        try:
            queued = start(boot, changes, sys.argv[1] == "--install")
        except boot.app_install.github_packages.InstallError as exc:
            raise Stop(str(exc)) from exc
    if queued:
        wait_for_job(boot.app_install)
    if sys.argv[1] == "--install":
        print("관리 화면으로 돌아가면 F5를 눌러 설치 결과를 확인해 주세요.", flush=True)
        if sys.stdin.isatty() and sys.stdout.isatty():
            try:
                input("확인 후 Enter를 누르세요. Bash를 마치려면 다음 줄에 exit를 입력하세요. ")
            except (EOFError, KeyboardInterrupt):
                pass


if __name__ == "__main__":
    try:
        main()
    except (Exception, KeyboardInterrupt) as error:
        code = (str(error) if isinstance(error, Stop) else "busy" if isinstance(error, BlockingIOError)
                else "timeout" if isinstance(error, (KeyboardInterrupt, subprocess.TimeoutExpired))
                else type(error).__name__)
        messages = {
            "usage": "전달받은 명령 전체를 복사해 주세요.",
            "busy": "다른 작업이 진행 중입니다. 완료한 뒤 다시 실행해 주세요.",
            "version": "대상 웹 설치기 버전과 일치하지 않습니다.",
            "platform": "대상 실피드1 OS가 아닙니다.",
            "unmanaged": "일부 구성 요소만 설치되어 있거나 다른 설치본이 있습니다. 임의로 삭제하지 마세요.",
            "download": "인터넷 연결을 확인한 뒤 다시 실행해 주세요.",
            "install": "설치 기록은 sudo journalctl -u sylphid-web-install.service -n 40 --no-pager -o cat 명령으로 확인할 수 있습니다.",
            "timeout": "설치가 진행 중일 수 있습니다. 관리 화면에서 상태를 확인해 주세요.",
            "space": "저장 공간이 부족합니다.",
            "settings": "설치 후 실행 상태를 확인하지 못했습니다.",
        }
        print("설치 확인 필요 [" + code + "]", messages.get(code, ""),
              "문제가 계속되면 이 화면을 반오디오에 보내 주세요.", file=sys.stderr)
        sys.exit(1)
