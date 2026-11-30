#!/usr/bin/env python3
"""BMP → PNG 변환 (PIL 없이). 한글(hwpx) 문서에 들어 있는 그림은 BinData/*.bmp로 들어 있다.
사용법: python bmp_to_png.py input.bmp output.png
hwpx에서 그림 꺼내기: python -c "import zipfile;zipfile.ZipFile('파일.hwpx').extractall('hwpx')" → hwpx/BinData/
"""
import struct, sys, zlib

def convert(src, dst):
    b = open(src, "rb").read()
    off = struct.unpack_from("<I", b, 10)[0]
    w, h, _, bpp, comp = struct.unpack_from("<iiHHI", b, 18)
    if comp not in (0, 3):
        raise SystemExit(f"압축 BMP(comp={comp})는 지원하지 않음")
    pal = None
    if bpp <= 8:
        n = struct.unpack_from("<I", b, 46)[0] or (1 << bpp)
        pal = [b[54 + 4 * i:54 + 4 * i + 3][::-1] for i in range(n)]
    rowsize = ((bpp * abs(w) + 31) // 32) * 4
    rows = []
    for y in range(abs(h)):
        r = b[off + y * rowsize: off + (y + 1) * rowsize]
        out = bytearray()
        for x in range(w):
            if bpp == 24: out += r[3 * x:3 * x + 3][::-1]
            elif bpp == 32: out += r[4 * x:4 * x + 3][::-1]
            elif bpp == 8: out += pal[r[x]]
            elif bpp == 4: out += pal[(r[x // 2] >> (4 * (1 - x % 2))) & 15]
            elif bpp == 1: out += pal[(r[x // 8] >> (7 - x % 8)) & 1]
        rows.append(bytes(out))
    if h > 0:
        rows = rows[::-1]
    raw = b"".join(b"\x00" + r for r in rows)
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, abs(h), 8, 2, 0, 0, 0)) \
        + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    open(dst, "wb").write(png)

if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2])
    print("ok")
