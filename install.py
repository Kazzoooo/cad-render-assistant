"""Install a verified Linux wheel in a new private directory. No network by default."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shlex
import shutil
import subprocess
import sys
import venv
import zipfile

ROOT = Path(__file__).resolve().parent
WHEEL = "cad_render_assistant-1.0.0-py3-none-linux_x86_64.whl"
WHEEL_HASH = "2bbb96e7d2615fe80a63e6652bf9c121b59803c9b6c3901d5beff678f61599ad"
LOCK_HASH = "40df2a4a147b24b665af73a6f4e5425ac6231d04cfd87eba260302d6698a8e34"
START = ("import sys; sys.path.insert(0,sys.argv.pop(1)); "
         "from cad_render_assistant.cli import main; raise SystemExit(main())")


def verified(name, digest):
    path = ROOT / name
    if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"파일 무결성 확인 실패. {name}")
    return path


def private_python(target, lock, wheelhouse):
    env = target / "venv"
    venv.EnvBuilder(with_pip=True, symlinks=True).create(env)
    python = env / "bin/python"
    pip = [python, "-I", "-B", "-m", "pip", "--isolated", "--disable-pip-version-check", "--no-cache-dir"]
    sources = (["--no-index", "--find-links", wheelhouse.resolve().as_uri()] if wheelhouse
               else ["--index-url", "https://pypi.org/simple"])
    clean = dict(os.environ, PIP_CONFIG_FILE=os.devnull)
    subprocess.run([*pip, "install", *sources, "--no-deps", "--require-hashes",
                    "--only-binary=:all:", "-r", lock], env=clean, stdout=sys.stderr, check=True)
    subprocess.run([*pip, "check"], env=clean, stdout=sys.stderr, check=True)
    return python


def install(args):
    if sys.platform != "linux" or platform.machine() != "x86_64" or sys.version_info[:2] != (3, 12):
        raise ValueError("Linux x86_64와 Python 3.12에서 실행해 주세요.")
    location = args.prefix.expanduser().absolute()
    # Preserve the last component for the exclusive mkdir, but do not record
    # an extraction directory in the permanent launcher via "/unpacked/../".
    target = location.parent.resolve() / location.name
    if any(c in str(target) for c in (":", "\n", "\r")):
        raise ValueError("설치 경로에 콜론이나 줄바꿈을 넣을 수 없습니다.")
    wheel = verified(WHEEL, WHEEL_HASH)
    lock = verified("requirements-linux.txt", LOCK_HASH)
    if args.wheelhouse and not args.wheelhouse.is_dir():
        raise ValueError("--wheelhouse에 압축을 푼 wheel 폴더를 지정해 주세요.")
    mode = "existing"
    if args.download:
        mode = "download"
    elif args.wheelhouse:
        mode = "offline"
    elif args.wasm_only:
        mode = "wasm"
    if mode == "existing":
        from importlib.util import find_spec
        missing = [key for key in ("OCP", "PIL", "ezdxf") if find_spec(key) is None]
        if missing and args.download_if_missing:
            mode = "download"
        elif missing:
            raise ValueError("현재 Python에 없는 모듈 " + ", ".join(missing)
                             + ". 기존 CAD 가상환경을 선택하거나 --wheelhouse 또는 --download를 사용하세요.")
    # Exclusively claim a new destination. Never replace or repair another installation.
    target.mkdir(parents=True, mode=0o700, exist_ok=False)
    created = target.stat()
    try:
        python = Path(sys.executable)
        if mode in ("download", "offline"):
            python = private_python(target, lock, args.wheelhouse)
        lib = target / "lib"
        app = lib / "cad_render_assistant"
        with zipfile.ZipFile(wheel) as package:
            for item in package.infolist():
                if item.filename.startswith("cad_render_assistant/"):
                    package.extract(item, lib)
        (app / "sculta").chmod(0o755)
        for name in ("SKILL.md", "README.ko.md", "THIRD_PARTY_NOTICES.md"):
            shutil.copyfile(app / name, target / name)
        launch = [str(python), "-B", "-E", "-P", "-X", "utf8", "-c", START, str(lib)]
        test = subprocess.run([*launch, "doctor", *(["--wasm"] if args.wasm_only else [])],
                              cwd=target, check=True, capture_output=True, text=True,
                              encoding="utf8", errors="replace", timeout=100)
        report = json.loads(test.stdout)
        if not report.get("ok"):
            raise ValueError("설치 검사 실패")
        entry = target / "cad-render"
        entry.write_text('#!/bin/sh\nexec ' + shlex.join(launch) + ' "$@"\n', encoding="utf8")
        entry.chmod(0o755)
        report.update(command=str(entry), skill=str(target / "SKILL.md"), installation=mode)
        print(json.dumps(report, ensure_ascii=False, indent=2))
    except BaseException:
        if not target.is_symlink() and target.exists() and os.path.samestat(created, target.stat()):
            shutil.rmtree(target)
        raise


def main():
    parser = argparse.ArgumentParser(description="새 폴더에만 설치합니다. 기본 설정은 현재 Python을 그대로 씁니다.")
    parser.add_argument("--prefix", required=True, type=Path, help="새 설치 폴더의 경로")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--download-if-missing", action="store_true",
                      help="현재 Python에 필요한 모듈이 없을 때만 새 환경에 해시 고정 wheel을 다운로드")
    mode.add_argument("--download", action="store_true", help="전용 가상환경을 만들고 PyPI에서 고정 버전만 설치")
    mode.add_argument("--wheelhouse", type=Path, help="전용 가상환경에 지정한 로컬 wheel만 설치")
    mode.add_argument("--wasm-only", action="store_true", help="Node를 사용해 STEP과 PNG 미리보기만 검사")
    try:
        install(parser.parse_args())
    except FileExistsError:
        sys.exit("지정한 경로가 이미 있습니다. 기존 cad-render doctor를 실행하거나 새 경로를 지정하세요.")
    except subprocess.CalledProcessError as exc:
        sys.exit(f"설치 단계 실패 (코드 {exc.returncode}). {(exc.stderr or '')[-600:]}")
    except (OSError, ValueError, subprocess.TimeoutExpired, zipfile.BadZipFile) as exc:
        sys.exit(f"설치 실패. {exc}")


if __name__ == "__main__":
    main()
