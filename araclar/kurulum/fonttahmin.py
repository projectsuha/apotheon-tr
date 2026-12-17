# Font XNB: orijinal DXT dokusundan, xnb araci zincirinin (DXT coz -> alfa ac (ceil) -> PNG -> alfa carp (floor))
# uretecegi pikselleri tahmin eder. Ayni hesap C# tarafinda birebir tekrarlanir.
import struct, math
def r7(b, o):
    n = sh = 0
    while True:
        x = b[o]; o += 1; n |= (x & 0x7f) << sh; sh += 7
        if not x & 0x80: return n, o
def tex_ofs(b):
    """Acik (sikistirilmamis) XNB icindeki SpriteFont dokusunun yerini bulur: (format,w,h,veri_ofs,veri_len) ya da None"""
    if len(b) < 14 or b[:3] != b'XNB' or b[5] & 0x80: return None
    o = 10; n, o = r7(b, o); names = []
    if n < 1 or n > 64: return None
    for _ in range(n):
        l, o = r7(b, o); names.append(b[o:o+l].decode('utf-8','replace')); o += l + 4
    if not names or 'SpriteFontReader' not in names[0]: return None
    _, o = r7(b, o); _, o = r7(b, o); _, o = r7(b, o)  # shared, primary, texture reader
    fmt, w, h, mip, size = struct.unpack_from('<iIIII', b, o); o += 20
    return fmt, w & 0xffff, h & 0xffff, o, size
def unpack565(c):
    r = c >> 11 & 0x1f; g = c >> 5 & 0x3f; bl = c & 0x1f
    return [r << 3 | r >> 2, g << 2 | g >> 4, bl << 3 | bl >> 2]
def lerp(a, b, t): return [math.floor(x * (1 - t) + y * t) for x, y in zip(a, b)]
def dxt3_rgba(data, w, h):
    out = bytearray(w * h * 4); p = 0
    for by in range(0, h, 4):
        for bx in range(0, w, 4):
            blk = data[p:p+16]; p += 16
            al = []
            for i in range(8):
                q = blk[i]; lo = q & 0x0f; hi = q & 0xf0
                al += [lo | lo << 4, hi | hi >> 4]
            c1 = blk[8] | blk[9] << 8; c2 = blk[10] | blk[11] << 8
            u1 = unpack565(c1); u2 = unpack565(c2)
            codes = [u1, u2, lerp(u1, u2, 1/3), lerp(u1, u2, 2/3)]
            for i in range(16):
                idx = blk[12 + i // 4] >> (2 * (i % 4)) & 3
                x = bx + i % 4; y = by + i // 4
                if x < w and y < h:
                    k = (y * w + x) * 4; c = codes[idx]
                    out[k:k+3] = bytes(c); out[k+3] = al[i]
    return out
def premul_roundtrip(px):
    out = bytearray(px)
    for k in range(0, len(px), 4):
        a = px[k+3]
        for j in range(3):
            v = px[k+j]
            if a == 0: u = 255 if v > 0 else 0
            else: u = min(math.ceil(v * (255 / a)), 255)
            out[k+j] = math.floor(u * (a / 255))
    return out
def predict(src, dst):
    """dst uzunlugunda tahmin dizisi (doku disi sifir) ya da None"""
    ts = tex_ofs(src); td = tex_ofs(dst)
    if not ts or not td or ts[0] != 5 or td[0] != 0 or ts[1] != td[1] or td[2] < ts[2]: return None
    px = premul_roundtrip(dxt3_rgba(src[ts[3]:ts[3]+ts[4]], ts[1], ts[2]))
    pred = bytearray(len(dst)); pred[td[3]:td[3]+len(px)] = px
    return pred
