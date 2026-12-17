# Orijinal + yamali dosyadan .atrp fark dosyasi uretir.
# Bicim: "ATRP1"|"ATRP2" | kaynak_sha256(32) | hedef_sha256(32) | ham deflate(ops)
# ops: 0x01 COPY varint(ofs) varint(len) | 0x02 ADD varint(len) bytes | 0x00 son
# ATRP1: ops, kaynak dosyaya (sikistirmasi acilmis XNB ise acik haline) uygulanir -> hedef.
# ATRP2 (font): ops sonucu "artik"tir; hedef = artik + tahmin(acik kaynak)  (bayt bayt, mod 256).
#   Tahmin, orijinal DXT dokusundan hesaplanir (fonttahmin.py); boylece orijinal glif pikselleri tasinmaz.
import hashlib, zlib
import fonttahmin as T
B = 16
def varint(n):
    o = bytearray()
    while True:
        b = n & 0x7f; n >>= 7
        if n: o.append(b | 0x80)
        else: o.append(b); return bytes(o)
def diff(src, dst):
    idx = {}
    for i in range(0, len(src) - B + 1):
        k = src[i:i+B]
        if k not in idx: idx[k] = i
    ops = bytearray(); add = bytearray(); j = 0; last = 0
    def flush():
        if add:
            ops.append(2); ops.extend(varint(len(add))); ops.extend(add); add.clear()
    while j < len(dst):
        best_o = best_l = 0
        for cand in (last, idx.get(dst[j:j+B])):
            if cand is None or cand >= len(src): continue
            l = 0
            while j + l < len(dst) and cand + l < len(src) and src[cand+l] == dst[j+l]: l += 1
            if l > best_l: best_o, best_l = cand, l
        if best_l >= 8:
            flush(); ops.append(1); ops.extend(varint(best_o)); ops.extend(varint(best_l))
            j += best_l; last = best_o + best_l
        else:
            add.append(dst[j]); j += 1
    flush(); ops.append(0)
    return bytes(ops)
def deflate(b):
    c = zlib.compressobj(9, zlib.DEFLATED, -15); return c.compress(b) + c.flush()
def make(srcp, dstp, outp, acik=None):
    s = open(srcp, 'rb').read(); d = open(dstp, 'rb').read()
    base = acik if acik is not None else s
    pred = T.predict(base, d)
    if pred is not None:
        magic = b'ATRP2'; target = bytes((x - y) & 0xff for x, y in zip(d, pred))
    else:
        magic = b'ATRP1'; target = d
    open(outp, 'wb').write(magic + hashlib.sha256(s).digest() + hashlib.sha256(d).digest() + deflate(diff(base, target)))
def apply(srcp, patchp, acik=None):
    p = open(patchp, 'rb').read(); s0 = open(srcp, 'rb').read()
    assert p[:4] == b'ATRP' and hashlib.sha256(s0).digest() == p[5:37]
    s = acik if acik is not None else s0
    ops = zlib.decompress(p[69:], -15); i = 0; out = bytearray()
    def rv():
        nonlocal i; n = sh = 0
        while True:
            b = ops[i]; i += 1; n |= (b & 0x7f) << sh; sh += 7
            if not b & 0x80: return n
    while True:
        t = ops[i]; i += 1
        if t == 0: break
        if t == 1: o = rv(); l = rv(); out += s[o:o+l]
        else: l = rv(); out += ops[i:i+l]; i += l
    if p[:5] == b'ATRP2':
        pred = T.predict(s, bytes(out)); out = bytearray((x + y) & 0xff for x, y in zip(out, pred))
    assert hashlib.sha256(out).digest() == p[37:69]
    return bytes(out)
