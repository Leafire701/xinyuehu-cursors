"""Build, assemble the user-facing release, and create deterministic ZIP archives."""
from __future__ import annotations

import hashlib
import os
import shutil
import zipfile
from pathlib import Path

import build

ROOT = Path(__file__).resolve().parent.parent
VERSION = build.VERSION
DIST = ROOT / "dist" / f"Xinyuehu-Cursors-v{VERSION}"
RELEASE = ROOT / "release"
WIN_ZIP = RELEASE / f"Xinyuehu-Cursors-v{VERSION}-win.zip"
SRC_ZIP = RELEASE / f"xinyuehu-cursors-v{VERSION}-source.zip"


def normalize_scripts():
    """Windows PowerShell 5.1 needs UTF-8 BOM for Chinese; BAT wants CRLF."""
    for p in sorted((ROOT / "installer").iterdir()):
        if p.suffix.lower() == ".ps1":
            text = p.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
            p.write_bytes(b"\xef\xbb\xbf" + text.replace("\n", "\r\n").encode("utf-8"))
        elif p.suffix.lower() == ".bat":
            text = p.read_text(encoding="ascii").replace("\r\n", "\n").replace("\r", "\n")
            p.write_bytes(text.replace("\n", "\r\n").encode("ascii"))


def assemble_release():
    installer = ROOT / "installer"
    for name in ("install.ps1", "uninstall.ps1", "Install.bat", "Uninstall.bat"):
        shutil.copyfile(installer / name, DIST / name)
    shutil.copyfile(installer / "README-release.md", DIST / "README.md")
    for name in ("LICENSE", "LICENSE-ARTWORK.md", "ARTWORK.md"):
        shutil.copyfile(ROOT / name, DIST / name)
    (DIST / "preview").mkdir(exist_ok=True)
    for name in ("all.png", "xinyuehu.gif"):
        shutil.copyfile(ROOT / "preview" / name, DIST / "preview" / name)


def deterministic_zip(target: Path, files: list[tuple[Path, str]]):
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path, arc in sorted(files, key=lambda x: x[1]):
            zi = zipfile.ZipInfo(arc, date_time=(2026, 12, 23, 0, 0, 0))
            zi.external_attr = (0o100644 & 0xFFFF) << 16
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi._compresslevel = 9
            z.writestr(zi, path.read_bytes())


def zip_release():
    files = []
    for p in sorted(DIST.rglob("*")):
        if p.is_file():
            files.append((p, f"{DIST.name}/{p.relative_to(DIST).as_posix()}"))
    deterministic_zip(WIN_ZIP, files)
    return WIN_ZIP


def zip_source():
    excluded_dirs = {".git", "release", "__pycache__", ".pytest_cache", ".venv", "venv", ".idea"}
    files = []
    for base, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in excluded_dirs]
        for name in names:
            p = Path(base) / name
            rel = p.relative_to(ROOT)
            if name.startswith("test_") and p.suffix.lower() == ".png":
                continue
            if p.suffix.lower() in (".pyc", ".log"):
                continue
            files.append((p, f"xinyuehu-cursors-{VERSION}/{rel.as_posix()}"))
    deterministic_zip(SRC_ZIP, files)
    return SRC_ZIP


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    normalize_scripts()
    build.build(verbose=True)
    assemble_release()
    RELEASE.mkdir(parents=True, exist_ok=True)
    zip_release()
    zip_source()
    lines = []
    for p in (WIN_ZIP, SRC_ZIP):
        lines.append(f"{sha256(p)}  {p.name}")
    (RELEASE / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\nRelease artifacts:")
    for p in (WIN_ZIP, SRC_ZIP):
        print(f"  {p.relative_to(ROOT)}  {p.stat().st_size:,} bytes  sha256={sha256(p)}")
    print(f"  {DIST.relative_to(ROOT)}  {len(list(DIST.rglob('*')))} entries")


if __name__ == "__main__":
    main()
