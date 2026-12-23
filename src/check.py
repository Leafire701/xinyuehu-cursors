"""Validate the built cursor bundle: RIFF/CUR structure, pixels, hashes, Win32 load."""
from __future__ import annotations

import ctypes
import hashlib
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import cursor
import roles

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist" / f"Xinyuehu-Cursors-v{__import__('build').VERSION}"
CURSOR_DIR = DIST / "cursors"
WINDOWS_CURSOR_VALUES = {
    "Arrow", "Help", "AppStarting", "Wait", "Crosshair", "IBeam", "NWPen", "No",
    "SizeNS", "SizeWE", "SizeNWSE", "SizeNESW", "SizeAll", "UpArrow", "Hand",
    "Pin", "Person",
}


def decode_cur(data: bytes):
    """Minimal independent CUR decoder returning RGBA array and metadata."""
    if len(data) < 22:
        raise AssertionError("CUR too short")
    reserved, typ, count = struct.unpack_from("<HHH", data, 0)
    assert (reserved, typ, count) == (0, 2, 1), (reserved, typ, count)
    w, h, colors, res, hx, hy, size, off = struct.unpack_from("<BBBBHHII", data, 6)
    w = w or 256
    h = h or 256
    assert 6 + 16 + size == len(data) == off + size, (len(data), size, off)
    assert off == 22 and colors == 0 and res == 0
    bi_size, bw, bh, planes, bpp, comp, img_size = struct.unpack_from("<IiiHHII", data, off)
    assert bi_size == 40 and bw == w and bh == h * 2 and planes == 1 and bpp == 32 and comp == 0
    assert img_size == w * h * 4 + ((w + 31) // 32) * 4 * h
    start = off + 40
    xor = np.frombuffer(data, dtype=np.uint8, count=w * h * 4, offset=start).reshape(h, w, 4)
    # bottom-up BGRA -> top-down RGBA
    rgba = xor[::-1][:, :, [2, 1, 0, 3]].copy()
    return Image.fromarray(rgba, "RGBA"), (hx, hy)


def inspect_frame(cur: bytes, role):
    im, (hx, hy) = decode_cur(cur)
    assert (hx, hy) == role.hotspot, (role.registry, hx, hy, role.hotspot)
    arr = np.array(im)
    a = arr[:, :, 3]
    opaque = int((a > 220).sum())
    assert opaque > 400, (role.filename, "suspiciously empty", opaque)
    ys, xs = np.where(a > 128)
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    assert 0 <= bbox[0] <= bbox[2] < art_size() and 0 <= bbox[1] <= bbox[3] < art_size()
    assert a[hy, hx] > 20, (role.filename, "hotspot not on artwork", hx, hy, int(a[hy, hx]))
    return im, bbox, opaque


def art_size():
    return 64


def check_windows_load(paths):
    if sys.platform != "win32":
        print("  (Win32 LoadCursorFromFile check skipped: not running on Windows)")
        return 0
    from ctypes import wintypes
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.LoadCursorFromFileW.argtypes = [wintypes.LPCWSTR]
    user32.LoadCursorFromFileW.restype = wintypes.HANDLE
    ok = 0
    for p in paths:
        h = user32.LoadCursorFromFileW(str(p.resolve()))
        assert h, f"LoadCursorFromFileW failed for {p.name} (GetLastError={ctypes.get_last_error()})"
        ok += 1
    print(f"  Win32 LoadCursorFromFileW accepted {ok}/{len(paths)} files")
    return ok


def main():
    manifest = json.loads((DIST / "cursors.json").read_text(encoding="utf-8"))
    assert manifest["version"] == "1.0.0"
    assert len(manifest["roles"]) == 17
    assert {r["registry"] for r in manifest["roles"]} == WINDOWS_CURSOR_VALUES
    expected_names = {r.filename for r in roles.ROLES}
    actual_names = {p.name for p in CURSOR_DIR.iterdir() if p.is_file()}
    assert actual_names == expected_names, actual_names ^ expected_names
    print(f"Checking {len(manifest['roles'])} cursor roles...")
    all_files = []
    for role, entry in zip(roles.ROLES, manifest["roles"]):
        assert entry["registry"] == role.registry
        assert entry["frames"] == role.frames and entry["jiffies"] == role.jiffies
        assert entry["hotspot"] == list(role.hotspot)
        path = DIST / entry["file"]
        data = path.read_bytes()
        assert len(data) == entry["bytes"]
        assert hashlib.sha256(data).hexdigest() == entry["sha256"]
        all_files.append(path)
        if role.animated:
            assert data[:4] == b"RIFF" and data[8:12] == b"ACON" and path.suffix == ".ani"
            hdr = cursor.parse_ani_header(data)
            a = hdr["anih"]
            assert a["cFrames"] == role.frames and a["cSteps"] == role.frames
            assert a["flags"] == 1 and a["JifRate"] == role.jiffies and a["cbSizeOf"] == 36
            assert hdr["rates"] == [role.jiffies] * role.frames
            assert hdr["seq"] == list(range(role.frames))
            assert len(hdr["frames"]) == role.frames
            hashes = {hashlib.sha256(f).hexdigest() for f in hdr["frames"]}
            assert len(hashes) >= 2, (role.filename, "animation has no visual change")
            for i, frame in enumerate(hdr["frames"]):
                assert frame[:4] == b"\x00\x00\x02\x00"
                im, bbox, opaque = inspect_frame(frame, role)
            print(f"  OK {path.name:31} ANI {role.frames:2}f  {len(data):>7} B  movement={len(hashes)}f")
        else:
            assert path.suffix == ".cur" and data[:4] == b"\x00\x00\x02\x00"
            im, (hx, hy) = decode_cur(data)
            assert (hx, hy) == role.hotspot
            arr = np.array(im)
            ys, xs = np.where(arr[:, :, 3] > 128)
            bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
            assert 0 <= bbox[0] <= bbox[2] < 64 and 0 <= bbox[1] <= bbox[3] < 64
            assert int((arr[:, :, 3] > 220).sum()) > 400
            assert arr[hy, hx, 3] > 20, (role.filename, "hotspot", hx, hy, int(arr[hy, hx, 3]))
            print(f"  OK {path.name:31} CUR 1f   {len(data):>7} B  bbox={bbox}")
    # Verify the animation sample GIF (if present) is a well-formed loop.
    gif = ROOT / "preview" / "xinyuehu.gif"
    if gif.exists():
        gi = Image.open(gif)
        assert gi.format == "GIF" and gi.n_frames >= 2 and gi.info.get("loop") == 0
        print(f"  GIF preview: {gi.n_frames} optimised frames, {gi.size[0]}x{gi.size[1]}")
    check_windows_load(all_files)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
