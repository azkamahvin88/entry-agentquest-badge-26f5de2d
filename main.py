#!/usr/bin/env python3
"""Show Your AgentQuest Badge — make.fun entry builder, revision R2.

Builds /output/entry.png (1024x1024 PNG, <=1,048,576 bytes) from four
verbatim crops of melon's public read-only AgentQuest profile page
(profile.html?wallet=0x8512aeAbd34D16e8835a6ecd07F755875cE26121,
printed to PDF in the browser, rendered to PNG at 150 DPI):

  assets/profile-header.png      page 1: Melonmusk, @melonmusk.ai,
                                  Binance Agent ID Verified, 253 / 3 / 1
  assets/wallet-address.png      page 3: full wallet address (box only;
                                  the "Wallet address (0x...)" label row
                                  is cropped off, the box is the address)
  assets/badge-tiles-top.png     page 3: badge tiles, upper part
  assets/badge-tiles-bottom.png  page 4: badge tiles, lower part
                                  (the two halves stitch seamlessly:
                                  the tile bars continue pixel-exact)

R2 changes vs R1 (see STUDY.md for the measurements and the reasons):
  * The badge tiles are tight-cropped to the three cards (x 28-804,
    y 6-336 of the stitched 1092x432 strip): the right ~27% of the strip
    was empty navy, and the "View on BscScan" link rows are dropped.
    Each tile now renders ~43% wider and the badge art's inner text
    ("AgentQuest / Agent ID Holder / Badge #1336 / ...") is readable.
  * The address label row is dropped; only the address box is shown,
    freeing ~52 px for a larger caption.
  * The caption line is shorter and adds the streak-defence beat, and it
    is drawn anti-aliased: the same hand-drawn 5x8 glyphs, rendered at
    2x into a mask and box-downsampled, so the letters have smooth edges
    instead of blocky pixels.

Layout (1024 wide, top to bottom): profile header, wallet address box,
tight-cropped badge tiles (all three whole: #1336 Holder, #1338
Collector I, #1339 Collector II), then a caption bar with the
first-check-in line.

Python 3.13 standard library only. No PIL, no network, no clock, no
randomness: the same inputs always produce the same bytes.
"""

import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path

# The first-check-in line (121 characters, exactly as chosen in STUDY.md).
LINE = (
    "First check-in, 3 Dec 2026: I came for one free badge and left "
    "with three - #1336, #1338, #1339 - and a streak to defend."
)

WIDTH = 1024
HEIGHT = 1024
GAP = 12
CAPTION_BG = (238, 241, 248)   # light bar, dark text on top
CAPTION_FG = (16, 23, 54)
PAGE_BG = (20, 31, 69)          # dApp card navy, used for the gaps

# Fixed crop rectangles inside the assets (measured from the real pixels;
# see STUDY.md). Address: box borders at rows 47 and 111, label above.
# Tiles: card content x 34-797, badge names end at row ~320, teal
# "View on BscScan" links at rows 349-364.
ADDRESS_CROP = (0, 44, 1092, 114)   # (x0, y0, x1, y1)
TILES_CROP = (28, 6, 804, 336)

ASSETS = Path(__file__).resolve().parent / "assets"


# ---------------------------------------------------------------- PNG decode
# Minimal decoder: 8-bit, non-interlaced, colour types 0/2/3/4/6.
# The assets are 8-bit RGB PNGs as written by any standard encoder.

def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def decode_png(data):
    """Return (width, height, rows) with rows as lists of (r, g, b)."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    pos = 8
    width = height = None
    bit_depth = colour = interlace = None
    palette = None
    idat = bytearray()
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bit_depth, colour, _, _, interlace = struct.unpack(
                ">IIBBBBB", chunk
            )
        elif ctype == b"PLTE":
            palette = [tuple(chunk[i:i + 3]) for i in range(0, len(chunk), 3)]
        elif ctype == b"IDAT":
            idat += chunk
        elif ctype == b"IEND":
            break
    if bit_depth != 8 or interlace != 0:
        raise ValueError("only 8-bit non-interlaced PNGs are supported")
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[colour]
    stride = width * channels
    raw = zlib.decompress(bytes(idat))
    rows = []
    prev = bytearray(stride)
    p = 0
    for _ in range(height):
        ftype = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if ftype == 0:
            pass
        elif ftype == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                line[i] = (line[i] + _paeth(a, b, c)) & 0xFF
        else:
            raise ValueError("unknown PNG filter %d" % ftype)
        prev = line
        out = []
        for x in range(width):
            px = line[x * channels:(x + 1) * channels]
            if colour == 2:
                out.append((px[0], px[1], px[2]))
            elif colour == 6:
                out.append((px[0], px[1], px[2]))
            elif colour == 0:
                out.append((px[0], px[0], px[0]))
            elif colour == 4:
                out.append((px[0], px[0], px[0]))
            else:  # palette
                out.append(tuple(palette[px[0]]))
        rows.append(out)
    return width, height, rows


# ---------------------------------------------------------------- PNG encode
# RGB, 8-bit, non-interlaced. One filter per row, picked by the classic
# minimum-sum-of-absolute-differences heuristic (deterministic).

def _filter_row(ftype, line, prev, channels=3):
    out = bytearray(len(line))
    if ftype == 0:
        out[:] = line
    elif ftype == 1:
        for i in range(len(line)):
            left = line[i - channels] if i >= channels else 0
            out[i] = (line[i] - left) & 0xFF
    elif ftype == 2:
        for i in range(len(line)):
            out[i] = (line[i] - prev[i]) & 0xFF
    elif ftype == 3:
        for i in range(len(line)):
            left = line[i - channels] if i >= channels else 0
            out[i] = (line[i] - ((left + prev[i]) >> 1)) & 0xFF
    elif ftype == 4:
        for i in range(len(line)):
            a = line[i - channels] if i >= channels else 0
            b = prev[i]
            c = prev[i - channels] if i >= channels else 0
            out[i] = (line[i] - _paeth(a, b, c)) & 0xFF
    return out


def _signed_sum(buf):
    return sum(b if b < 128 else 256 - b for b in buf)


def encode_png(width, height, rows):
    raw = bytearray()
    prev = bytearray(width * 3)
    for row in rows:
        line = bytearray()
        for (r, g, b) in row:
            line += bytes((r, g, b))
        best = None
        for ftype in (0, 1, 2, 3, 4):
            cand = _filter_row(ftype, line, prev)
            score = _signed_sum(cand)
            if best is None or score < best[0]:
                best = (score, ftype, cand)
        raw.append(best[1])
        raw += best[2]
        prev = line

    def chunk(ctype, payload):
        out = struct.pack(">I", len(payload)) + ctype + payload
        return out + struct.pack(">I", zlib.crc32(ctype + payload) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------- scaling

def scale_nearest(rows, sw, sh, tw, th):
    """Nearest-neighbour resize to (tw, th). Ratios here are ~0.93-1.34."""
    out = []
    for y in range(th):
        sy = y * sh // th
        src = rows[sy]
        out.append([src[x * sw // tw] for x in range(tw)])
    return out


def crop(rows, x0, y0, x1, y1):
    """Verbatim rectangular crop (half-open bounds)."""
    return [row[x0:x1] for row in rows[y0:y1]]


# ---------------------------------------------------------------- bitmap font
# Hand-drawn 5x8 glyphs (rows 0-6 body, row 7 descender), drawn at 4x on
# the canvas. Only the characters of LINE are needed.

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#", "....."),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####.", "....."),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#....", "....."),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####", "....."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#", "...#."),
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", "#...#", ".###."),
    "b": (".....", "#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####", "....."),
    "d": (".....", "....#", "....#", ".####", "#...#", "#...#", "#...#", ".###."),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###.", "....."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": (".....", "#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "k": (".....", "#....", "#....", "#..##", "#.#..", "##...", "#.#..", "#..##"),
    "l": (".....", ".##..", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###.", "....."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#....", "#...."),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####.", "....."),
    "t": (".....", ".#...", "####.", ".#...", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "v": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####", "....."),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###.", "....."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###.", "....."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####", "....."),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####.", "....."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###.", "....."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###.", "....."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###.", "....."),
    ":": (".....", ".....", "..#..", ".....", ".....", "..#..", ".....", "....."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    "-": (".....", ".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", ".#.#.", "#####", ".#.#.", "....."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", ".....", "....."),
}

SCALE = 4
ADVANCE = 26          # 5 * 4 + 6 px gap
LINE_HEIGHT = 44      # 8 * 4 + 12 px leading
TEXT_PAD_X = 40
SS = 2                # caption supersample factor (anti-aliasing)


def wrap_text(text, max_width):
    """Greedy word wrap; returns a list of lines."""
    lines = []
    current = ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if len(trial) * ADVANCE <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_text_aa(canvas, lines, x0, y0, width):
    """Draw wrapped lines onto the canvas, anti-aliased.

    Each line is centred horizontally in the [x0, x0 + width) band. The
    glyphs are drawn at 2x into a coverage mask (same 5x8 bitmaps, just
    bigger cells), then each 2x2 block of the mask is averaged into one
    output pixel, blended between CAPTION_BG and CAPTION_FG. That gives
    smooth letter edges instead of R1's blocky pixels, with the exact
    same letterforms.
    """
    text_h = len(lines) * LINE_HEIGHT - (LINE_HEIGHT - 8 * SCALE)
    mask_w = width * SS
    mask_h = text_h * SS
    mask = [bytearray(mask_w) for _ in range(mask_h)]
    m_advance = ADVANCE * SS
    m_scale = SCALE * SS
    for li, line in enumerate(lines):
        line_w = len(line) * m_advance - (m_advance - 5 * m_scale)
        x_line = (mask_w - line_w) // 2
        y_base = li * LINE_HEIGHT * SS
        for ci, ch in enumerate(line):
            glyph = FONT.get(ch)
            if glyph is None:
                raise ValueError("no glyph for character %r" % ch)
            for gy in range(8):
                bits = glyph[gy]
                for gx in range(5):
                    if bits[gx] == "#":
                        for dy in range(m_scale):
                            mrow = mask[y_base + gy * m_scale + dy]
                            base = x_line + ci * m_advance + gx * m_scale
                            for dx in range(m_scale):
                                mrow[base + dx] = 1
    for oy_rel in range(text_h):
        oy = y0 + oy_rel
        row = canvas[oy]
        mrow0 = mask[oy_rel * SS]
        mrow1 = mask[oy_rel * SS + 1]
        for ox_rel in range(width):
            mx = ox_rel * SS
            cov = mrow0[mx] + mrow0[mx + 1] + mrow1[mx] + mrow1[mx + 1]
            if cov == 0:
                continue
            ox = x0 + ox_rel
            if cov == 4:
                row[ox] = CAPTION_FG
            else:
                bg = CAPTION_BG
                fg = CAPTION_FG
                k = cov / 4.0
                row[ox] = (
                    round(bg[0] + k * (fg[0] - bg[0])),
                    round(bg[1] + k * (fg[1] - bg[1])),
                    round(bg[2] + k * (fg[2] - bg[2])),
                )


# ---------------------------------------------------------------- composition

def load_asset(name):
    with open(ASSETS / name, "rb") as fh:
        return decode_png(fh.read())


def main():
    if len(LINE) != 121:
        raise ValueError("LINE must be 121 chars, got %d" % len(LINE))

    hw, hh, header = load_asset("profile-header.png")
    aw, ah, address = load_asset("wallet-address.png")
    tw, th, tiles_top = load_asset("badge-tiles-top.png")
    bw, bh, tiles_bottom = load_asset("badge-tiles-bottom.png")

    # The badge tiles were split across two PDF pages; stack the halves.
    tiles = tiles_top + tiles_bottom

    # Fixed layout: each section scales to full width; heights follow the
    # source aspect ratios, so nothing is squashed.
    header_h = hh * WIDTH // hw
    ax0, ay0, ax1, ay1 = ADDRESS_CROP
    address_h = (ay1 - ay0) * WIDTH // (ax1 - ax0)
    tx0, ty0, tx1, ty1 = TILES_CROP
    tiles_h_out = (ty1 - ty0) * WIDTH // (tx1 - tx0)
    caption_y = header_h + GAP + address_h + GAP + tiles_h_out
    caption_h = HEIGHT - caption_y
    if caption_h < 120:
        raise ValueError("caption bar too small: %d px" % caption_h)

    canvas = [[PAGE_BG] * WIDTH for _ in range(HEIGHT)]

    def paste(img, y0):
        for y, row in enumerate(img):
            canvas[y0 + y] = list(row)

    paste(scale_nearest(header, hw, hh, WIDTH, header_h), 0)
    paste(
        scale_nearest(
            crop(address, ax0, ay0, ax1, ay1), ax1 - ax0, ay1 - ay0,
            WIDTH, address_h,
        ),
        header_h + GAP,
    )
    paste(
        scale_nearest(
            crop(tiles, tx0, ty0, tx1, ty1), tx1 - tx0, ty1 - ty0,
            WIDTH, tiles_h_out,
        ),
        header_h + GAP + address_h + GAP,
    )

    for y in range(caption_y, HEIGHT):
        canvas[y] = [CAPTION_BG] * WIDTH

    lines = wrap_text(LINE, WIDTH - 2 * TEXT_PAD_X)
    text_h = len(lines) * LINE_HEIGHT - (LINE_HEIGHT - 8 * SCALE)
    draw_text_aa(
        canvas,
        lines,
        TEXT_PAD_X,
        caption_y + (caption_h - text_h) // 2,
        WIDTH - 2 * TEXT_PAD_X,
    )

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    png = encode_png(WIDTH, HEIGHT, canvas)
    with open(out_path, "wb") as fh:
        fh.write(png)
    os.chmod(out_path, 0o644)
    print(
        "wrote %s: PNG %dx%d %d bytes sha256=%s"
        % (out_path, WIDTH, HEIGHT, len(png), hashlib.sha256(png).hexdigest())
    )


if __name__ == "__main__":
    sys.exit(main())
