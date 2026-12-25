"""Pictures of the turning rotor -> one moving WebP: python weave.py DIR OUT.webp STILL.webp [milliseconds per picture]

The first picture holds the whole engine. Each later one holds only what moves and is laid over it, so the casing is stored
once and cannot flicker. Whatever has been drawn stays opaque, so the gaps between the last blades get a dark ground."""
import glob, io, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

GROUND = (46, 43, 38)
src, out, still_out, *more = sys.argv[1:]; ms = int(more[0]) if more else 70
load = lambda f: np.array(Image.open(f).convert("RGBA"))
still, frames = load(f"{src}/still.png"), [load(f) for f in sorted(glob.glob(f"{src}/[0-9][0-9].png"))]
high, wide = still.shape[:2]


def grow(mask, by):
    return np.array(Image.fromarray(mask.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(2 * by + 1) if by > 0 else ImageFilter.MinFilter(1 - 2 * by))) > 0


# What moves: the pixels that change, without single specks, and without the outline against the page.
low, top = np.min(frames, 0).astype(int), np.max(frames, 0).astype(int)
moves = grow(grow(grow((top - low).max(-1) > 16, 1), -2), 2)
page = Image.fromarray(np.where(top[..., 3] < 250, 255, 0).astype(np.uint8)).copy(); ImageDraw.floodfill(page, (0, 0), 128)
moves &= ~grow(np.array(page) == 128, 2)
print("moving part", round(moves.mean(), 3))


def ground(x):
    a = x[..., 3:].astype(float) / 255; solid = np.dstack([x[..., :3] * a + np.array(GROUND) * (1 - a), np.full(a.shape, 255.)]).round().astype(np.uint8)
    return np.where(moves[..., None], solid, still)


def chunks(x, quality):
    """The coded alpha and colour of one picture, without the file around them."""
    f = io.BytesIO(); Image.fromarray(x).save(f, "WEBP", quality=quality, alpha_quality=100, method=6); d, at, found = f.getvalue(), 12, b""
    while at < len(d):
        size = struct.unpack("<I", d[at + 4:at + 8])[0]; size += size & 1
        if d[at:at + 4] in (b"ALPH", b"VP8 ", b"VP8L"): found += d[at:at + 8 + size]
        at += 8 + size
    return found


u24 = lambda n: struct.pack("<I", n)[:3]
chunk = lambda name, body: name + struct.pack("<I", len(body)) + body + b"\0" * (len(body) & 1)
ys, xs = np.nonzero(moves); x0, y0, x1, y1 = xs.min() // 2 * 2, ys.min() // 2 * 2, xs.max() + 1, ys.max() + 1
body = chunk(b"VP8X", b"\x12\0\0\0" + u24(wide - 1) + u24(high - 1)) + chunk(b"ANIM", b"\0\0\0\0" + struct.pack("<H", 0))
for i, f in enumerate(frames):
    f = ground(f)
    if i:
        f[..., 3] = np.where(moves, 255, 0); f = f[y0:y1, x0:x1]
    at = (x0, y0, x1 - x0, y1 - y0) if i else (0, 0, wide, high)
    body += chunk(b"ANMF", u24(at[0] // 2) + u24(at[1] // 2) + u24(at[2] - 1) + u24(at[3] - 1) + u24(ms) + b"\0" + chunks(f, 70 if i else 84))
open(out, "wb").write(b"RIFF" + struct.pack("<I", len(body) + 4) + b"WEBP" + body)
Image.fromarray(ground(still)).save(still_out, quality=88, method=6)
print(len(frames), "pictures,", len(body) // 1024, "KB")
