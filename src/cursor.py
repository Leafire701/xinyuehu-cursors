"""Small, dependency-free (except Pillow for RGBA input) Windows CUR/ANI writer."""
from __future__ import annotations

import struct
from typing import Iterable, Sequence

from PIL import Image


def _rgba(im: Image.Image) -> Image.Image:
    return im.convert("RGBA")


def cur_bytes(im: Image.Image, hotspot: tuple[int, int]) -> bytes:
    """Encode a single 32-bit BGRA cursor image as a Windows .cur file."""
    im = _rgba(im)
    w, h = im.size
    if not (0 <= hotspot[0] < w and 0 <= hotspot[1] < h):
        raise ValueError(f"hotspot {hotspot} outside {w}x{h}")
    if w > 256 or h > 256:
        raise ValueError("CUR images must be at most 256 pixels per side")
    px = im.load()
    # XOR bitmap: bottom-up BGRA.
    rows = []
    for y in range(h - 1, -1, -1):
        row = bytearray()
        for x in range(w):
            r, g, b, a = px[x, y]
            row += bytes((b, g, r, a))
        rows.append(bytes(row))
    xor = b"".join(rows)
    # AND mask: one bit per pixel, 1 where fully transparent; rows padded to DWORD.
    stride = ((w + 31) // 32) * 4
    mask_rows = []
    for y in range(h - 1, -1, -1):
        row = bytearray(stride)
        for x in range(w):
            if px[x, y][3] == 0:
                row[x // 8] |= 0x80 >> (x % 8)
        mask_rows.append(bytes(row))
    and_mask = b"".join(mask_rows)
    bi = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, len(xor) + len(and_mask),
                     0, 0, 0, 0)
    dib = bi + xor + and_mask
    header = struct.pack("<HHH", 0, 2, 1)
    entry = struct.pack("<BBBBHHII", w % 256, h % 256, 0, 0, hotspot[0], hotspot[1],
                        len(dib), 6 + 16)
    return header + entry + dib


def _chunk(tag: bytes, payload: bytes) -> bytes:
    if len(tag) != 4:
        raise ValueError("RIFF tag must be exactly four bytes")
    return tag + struct.pack("<I", len(payload)) + payload + (b"\x00" if len(payload) & 1 else b"")


def _info_chunk(title: str, artist: str, copyright_text: str) -> bytes:
    def sub(tag, text):
        return _chunk(tag, text.encode("utf-8") + b"\x00")
    payload = b"INFO" + sub(b"INAM", title) + sub(b"IART", artist) + sub(b"ICOP", copyright_text)
    return _chunk(b"LIST", payload)


def ani_bytes(frame_cursors: Sequence[bytes], hotspots: Sequence[tuple[int, int]],
              rate_jiffies: int | Sequence[int] = 7, title: str = "Xinyuehu Cursor",
              artist: str = "Xinyuehu Cursors contributors",
              copyright_text: str = "Fan-made original pixel art. Character IP belongs to Kuro Games.") -> bytes:
    """Encode full .cur frames into a Windows animated cursor (.ani) RIFF file.

    Each frame is supplied as a complete CUR byte string. Hotspots must match.
    `rate_jiffies` is either one hold time for every frame (1/60 s units) or one
    value per frame.
    """
    n = len(frame_cursors)
    if n == 0:
        raise ValueError("need at least one frame")
    if isinstance(rate_jiffies, int):
        rates = [rate_jiffies] * n
    else:
        rates = list(rate_jiffies)
    if len(rates) != n or any(r <= 0 for r in rates):
        raise ValueError("rate list must have one positive value per frame")
    # Validate the frame headers and hotspot agreement.
    for frame, hs in zip(frame_cursors, hotspots):
        if len(frame) < 22 or frame[:4] != b"\x00\x00\x02\x00":
            raise ValueError("frame is not a single-image CUR")
        hx, hy = struct.unpack_from("<HH", frame, 10)
        if (hx, hy) != tuple(hs):
            raise ValueError("hotspot mismatch in ANI frame")

    # anih header: 36 bytes. For AF_ICON frames dimensions etc. live in each CUR.
    anih = struct.pack("<9I", 36, n, n, 0, 0, 0, 0, rates[0], 1)
    chunks = []
    chunks.append(_info_chunk(title, artist, copyright_text))
    chunks.append(_chunk(b"anih", anih))
    chunks.append(_chunk(b"rate", struct.pack("<%dI" % n, *rates)))
    chunks.append(_chunk(b"seq ", struct.pack("<%dI" % n, *range(n))))
    frames_payload = b"fram" + b"".join(_chunk(b"icon", frame) for frame in frame_cursors)
    chunks.append(_chunk(b"LIST", frames_payload))
    body = b"ACON" + b"".join(chunks)
    return b"RIFF" + struct.pack("<I", len(body)) + body


def parse_ani_header(data: bytes) -> dict:
    """Parse the bits of an ANI needed by build/check tooling and tests."""
    if data[:4] != b"RIFF" or data[8:12] != b"ACON":
        raise ValueError("not an ACON RIFF")
    size = struct.unpack_from("<I", data, 4)[0]
    if size + 8 != len(data):
        raise ValueError("RIFF length mismatch")
    out = {"frames": [], "rates": [], "seq": [], "anih": None}
    pos = 12

    def walk(start: int, end: int, in_frames: bool = False):
        p = start
        while p + 8 <= end:
            tag = data[p:p+4]
            sz = struct.unpack_from("<I", data, p + 4)[0]
            payload = data[p+8:p+8+sz]
            if p + 8 + sz > end:
                raise ValueError("chunk overruns container")
            if tag == b"LIST":
                typ = payload[:4]
                if typ == b"fram":
                    walk(p + 12, p + 8 + sz, True)
                elif typ == b"INFO":
                    pass
                else:
                    walk(p + 12, p + 8 + sz, in_frames)
            elif tag == b"icon" and in_frames:
                out["frames"].append(payload)
            elif tag == b"anih":
                vals = struct.unpack("<9I", payload[:36])
                out["anih"] = dict(zip("cbSizeOf cFrames cSteps cx cy cBitCount cPlanes JifRate flags".split(), vals))
            elif tag == b"rate":
                out["rates"] = list(struct.unpack("<%dI" % (sz // 4), payload[:sz - sz % 4]))
            elif tag == b"seq ":
                out["seq"] = list(struct.unpack("<%dI" % (sz // 4), payload[:sz - sz % 4]))
            p += 8 + sz + (sz & 1)
    walk(pos, len(data))
    return out


CUR_EXT = ".cur"
ANI_EXT = ".ani"
