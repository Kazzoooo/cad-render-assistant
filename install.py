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
import tempfile
import venv
import zipfile

ROOT = Path(__file__).resolve().parent
WHEEL = "cad_render_assistant-1.1.2-py3-none-linux_x86_64.whl"
WHEEL_HASH = "5dd16c4a6e98806a6ccbab44a055c50569fec247ca50af4edb1487a26db0f6c3"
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


def supported():
    return (sys.platform == "linux" and platform.machine() == "x86_64"
            and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12))


def import_errors():
    # Isolate native library loading and don't import modules from the launch directory.
    errors = {}
    for name, code in {
        "OCP": ("from OCP.TopoDS import TopoDS; from OCP.STEPControl import STEPControl_Reader; "
                "raise SystemExit(not all(any(callable(getattr(TopoDS,n+s,None)) for s in ('','_s')) "
                "for n in ('Solid','Shell','Face','Edge')))"),
        "PIL": "from PIL import Image, ImageFont, ImageDraw",
        "ezdxf": "import ezdxf",
    }.items():
        try:
            r = subprocess.run([sys.executable, "-B", "-E", "-P", "-c", code],
                               capture_output=True, timeout=25)
            if r.returncode:
                errors[name] = "import failed"
        except (OSError, subprocess.TimeoutExpired) as exc:
            errors[name] = type(exc).__name__
    return errors


def preflight(prefix):
    target = prefix.expanduser().absolute()
    parent = next((p for p in target.parents if p.is_dir()), None)
    info = dict(platform=sys.platform, machine=platform.machine(), python=platform.python_version(),
                libc=platform.libc_ver(), supported=supported(), prefix_exists=os.path.lexists(target),
                existing_command=str(target / "cad-render") if (target / "cad-render").is_file() else None,
                free_bytes=shutil.disk_usage(parent).free if parent else None, writable=False,
                executable=False, subprocess=False, node=False, import_errors=None,
                network_allowed=None, persistent=None, attachments=None, recommendation="spec")
    if supported() and parent:
        try:
            with tempfile.TemporaryDirectory(dir=parent) as work:
                info["writable"] = True
                probe = Path(work) / "probe"
                probe.write_bytes(b"#!/bin/sh\nexit 0\n")
                probe.chmod(0o700)
                info["executable"] = subprocess.run([probe], timeout=5).returncode == 0
                info["subprocess"] = True
        except (OSError, subprocess.TimeoutExpired) as exc:
            info["probe_error"] = type(exc).__name__
        if info["executable"]:
            info["import_errors"] = import_errors()
            try:
                info["node"] = subprocess.run(
                    ["node", "-e", "new WebAssembly.Module(Uint8Array.of(0,97,115,109,1,0,0,0))"],
                    capture_output=True, timeout=10).returncode == 0
            except (OSError, subprocess.TimeoutExpired):
                pass
            info["recommendation"] = ("existing" if not info["import_errors"] else
                                      "wasm" if info["node"] else "spec")
    print(json.dumps(info, ensure_ascii=False, indent=2))


def install(args):
    if args.preflight:
        return preflight(args.prefix)
    if not supported():
        raise ValueError("Linux x86_64와 Python 3.12에서 실행해 주세요.")
    location = args.prefix.expanduser().absolute()
    # Preserve the last component for the exclusive mkdir, but do not record
    # an extraction directory in the permanent launcher via "/unpacked/../".
    target = location.parent.resolve() / location.name
    if os.path.lexists(target):
        raise FileExistsError(target)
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
        missing = import_errors()
        if missing and args.download_if_missing:
            mode = "download"
        elif missing:
            raise ValueError("현재 Python에서 불러올 수 없는 모듈 " + ", ".join(missing)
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
    mode.add_argument("--preflight", action="store_true", help="다운로드나 설치 없이 권한과 실행 환경 검사")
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
