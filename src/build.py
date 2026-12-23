"""Build all .cur/.ani files into a ready-to-ship folder."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

import art
import cursor
import roles

ROOT = Path(__file__).resolve().parent.parent
VERSION = "1.0.0"
DIST_NAME = f"Xinyuehu-Cursors-v{VERSION}"
DIST_DIR = ROOT / "dist" / DIST_NAME
CURSOR_DIR = DIST_DIR / "cursors"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def render_role(role: roles.Role):
    """Return the final outlined RGBA frames for a role."""
    frames = []
    for i in range(role.frames):
        raw = role.draw(i)
        if raw.size != (art.SIZE * art.S, art.SIZE * art.S):
            raise ValueError(f"{role.filename}: unexpected render size {raw.size}")
        frames.append(art.with_outline(raw))
    return frames


def build(dist_dir: Path = DIST_DIR, verbose: bool = True):
    # Only ever touch the generated directory inside this repository. Other
    # release files (installer, docs, preview) live beside cursors/ and are
    # copied in by package.py, so a plain rebuild does not remove them.
    resolved = dist_dir.resolve()
    expected_parent = (ROOT / "dist").resolve()
    if resolved.parent != expected_parent:
        raise ValueError(f"refusing to write unexpected directory: {resolved}")
    cur_dir = dist_dir / "cursors"
    if cur_dir.exists():
        try:
            shutil.rmtree(cur_dir)
        except OSError as exc:
            # Some sync/sandbox filters deny directory deletion but allow files
            # to be overwritten. In that case regenerate in place and prune
            # stale files afterwards.
            print(f"Note: clean removal blocked ({exc}); regenerating in place.")
    cur_dir.mkdir(parents=True, exist_ok=True)

    manifest = {"name": "Xinyuehu Cursors", "version": VERSION,
                "canvas": [art.SIZE, art.SIZE], "roles": []}
    for role in roles.ROLES:
        frames = render_role(role)
        frames_bytes = [cursor.cur_bytes(frame, role.hotspot) for frame in frames]
        if role.animated:
            data = cursor.ani_bytes(frames_bytes, [role.hotspot] * len(frames),
                                    rate_jiffies=role.jiffies,
                                    title="Xinyuehu Cursors - " + role.en,
                                    copyright_text="Original fan pixel art; character IP belongs to Kuro Games.")
        else:
            data = frames_bytes[0]
        path = cur_dir / (role.filename)
        path.write_bytes(data)
        entry = {
            "registry": role.registry, "zh": role.zh, "en": role.en,
            "file": f"cursors/{role.filename}", "format": role.extension.lstrip("."),
            "frames": role.frames, "jiffies": role.jiffies,
            "hotspot": list(role.hotspot), "bytes": len(data), "sha256": sha256(data),
        }
        manifest["roles"].append(entry)
        if verbose:
            print(f"  {role.filename:32} {role.frames:2} frame(s)  {len(data):7} B  {role.zh}")
    (dist_dir / "cursors.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                             encoding="utf-8")
    # Normally the fresh directory contains only expected files. After an
    # in-place rebuild, remove any role from an older version that is no longer generated.
    expected = {r.filename for r in roles.ROLES}
    for old in cur_dir.iterdir():
        if old.is_file() and old.name not in expected:
            old.unlink()
    if verbose:
        print(f"Built {len(roles.ROLES)} roles in {dist_dir}")
    return manifest


if __name__ == "__main__":
    build()
