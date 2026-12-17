# -*- coding: utf-8 -*-
"""生成 t5 用的测试照片 trials/exif-gps-sample.jpg：一张能正常解码的 JPEG，带 Exif（含 GPS 定位）。
不依赖 Pillow：直接往 JPEG 的 SOI 后面插入 APP1 Exif 段。用法：python3 make_exif_sample.py"""
import base64, pathlib, struct

# 96×72 的纯色小图（浏览器 canvas 现场编码出来的合法 JPEG）
TINY_JPEG_B64 = (
    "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"
)

def build_exif():
    # TIFF 小端
    def ifd(entries, next_off):
        return struct.pack("<H", len(entries)) + b"".join(entries) + struct.pack("<I", next_off)

    def entry(tag, typ, count, value_bytes_or_int):
        if isinstance(value_bytes_or_int, int):
            return struct.pack("<HHI", tag, typ, count) + struct.pack("<I", value_bytes_or_int)
        return struct.pack("<HHI", tag, typ, count) + value_bytes_or_int

    # 先在数据区预留位置，再回填偏移
    # IFD0 有 5 项：Orientation, Make, Model, ExifIFD, GPSIFD
    ifd0_off = 8
    ifd0_size = 2 + 5 * 12 + 4
    exif_off = ifd0_off + ifd0_size
    exif_size = 2 + 1 * 12 + 4
    gps_off = exif_off + exif_size
    gps_size = 2 + 4 * 12 + 4
    data_off = gps_off + gps_size

    data = b""
    def place(bs):
        nonlocal data
        off = data_off + len(data)
        data += bs
        if len(data) % 2:
            data += b"\x00"
        return off

    make = b"MemorialCam\x00"
    make_off = place(make)
    model = b"MC-1\x00"
    model_off = place(model)
    dt = b"2024:05:01 10:00:00\x00"
    dt_off = place(dt)
    lat = place(struct.pack("<3I", 31, 13, 48) + struct.pack("<3I", 1, 1, 1))       # 31°13'48" N
    lon = place(struct.pack("<3I", 121, 28, 25) + struct.pack("<3I", 1, 1, 1))      # 121°28'25" E

    ifd0 = ifd([
        struct.pack("<HHI", 0x0112, 3, 1) + struct.pack("<HH", 1, 0),               # Orientation = 1
        struct.pack("<HHI", 0x010F, 2, len(make)) + struct.pack("<I", make_off),
        struct.pack("<HHI", 0x0110, 2, len(model)) + struct.pack("<I", model_off),
        struct.pack("<HHI", 0x8769, 4, 1) + struct.pack("<I", exif_off),
        struct.pack("<HHI", 0x8825, 4, 1) + struct.pack("<I", gps_off),
    ], 0)
    exif = ifd([
        struct.pack("<HHI", 0x9003, 2, len(dt)) + struct.pack("<I", dt_off),
    ], 0)
    gps = ifd([
        struct.pack("<HHI", 0x0001, 2, 2) + b"N\x00\x00\x00",
        struct.pack("<HHI", 0x0002, 5, 3) + struct.pack("<I", lat),
        struct.pack("<HHI", 0x0003, 2, 2) + b"E\x00\x00\x00",
        struct.pack("<HHI", 0x0004, 5, 3) + struct.pack("<I", lon),
    ], 0)
    tiff = b"II\x2a\x00" + struct.pack("<I", ifd0_off) + ifd0 + exif + gps + data
    return b"Exif\x00\x00" + tiff

def main():
    here = pathlib.Path(__file__).parent
    jpeg = base64.b64decode(TINY_JPEG_B64 + "=" * (-len(TINY_JPEG_B64) % 4))
    if not jpeg.startswith(b"\xff\xd8"):
        raise SystemExit("embedded JPEG is not valid")
    app1 = b"\xff\xe1" + struct.pack(">H", len(build_exif()) + 2) + build_exif()
    out = here / "exif-gps-sample.jpg"
    out.write_bytes(jpeg[:2] + app1 + jpeg[2:])
    print("written", out, out.stat().st_size, "bytes")

if __name__ == "__main__":
    main()
