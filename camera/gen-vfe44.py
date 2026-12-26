#!/usr/bin/env python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#
"""Block state of the VFE 4.4 for a sensor mode, and its noise reduction.

vfe44/*.state holds the registers and the tables that the camera stack of the
3.10 build wrote for each sensor, one run a line. What libcamera decides, or
takes from the calibration of the modules as on the VFE 4.6, is replaced here:
black level (linearisation), tone curve, lens shading, white balance, colour
conversion, frame geometry. The tables with two banks get the same contents
in both. vfe44/*.noise holds the sets of the noise reduction, from the lowest
gain up.

  gen-vfe44.py state STATE OUT.bin WIDTHxHEIGHT ORDER BLACK WB MESH.txt [CROP]
  gen-vfe44.py noise NOISE OUT SET...

ORDER, WB, MESH and CROP as in gen-isp-records.py; BLACK: R,Gb,Gr,B at 12 bits.
OUT: the files are OUT-0.bin, OUT-1.bin and so on, one for each SET.
"""
import importlib.util
import os
import sys

spec = importlib.util.spec_from_file_location(
    "isprecords", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen-isp-records.py"))
vfe46 = importlib.util.module_from_spec(spec)
sys.dont_write_bytecode = True
spec.loader.exec_module(vfe46)

WRITE, MASK, DMI32, DMI64 = 0, 1, 3, 4
VERSION = 1

# Tables with two banks: the first and the second
BANKS = {0x01: 0x02, 0x03: 0x16, 0x04: 0x17, 0x09: 0x0a, 0x0b: 0x0c, 0x0d: 0x0e,
         0x20: 0x21, 0x22: 0x23, 0x24: 0x25, 0x26: 0x27, 0x28: 0x29, 0x2a: 0x2b,
         0x32: 0x33, 0x34: 0x35, 0x36: 0x37, 0x38: 0x39}

# The processing blocks; scalers, crops and statistics are the driver's
MODULES = 0xc27a7017
# Noise is for the post-processor to take away: the adaptive Bayer filter is off. The
# filter that takes the colours from the darks was off in the 3.10 build already
BAYER_FILTER = 1 << 31

# Luma and chroma from RGB, and what the chroma keeps for each hue: the plain
# ones of the VFE 4.6 state, that the colour matrices of the modules were tried with
CONVERSION = [0x4d, 0x96, 0x1d, 0, 0x00800083, 0x0fa90fa9, 0x00800080, 0x0fd40fd7, 0x00800080]
HUES = [0x000a1128, 0x00114628, 0x00464128, 0x00412d28, 0x002d0a28,
        0x00ecfde2, 0x00fde7e2, 0x00e7c9e2, 0x00c9a6e2, 0x00a6ece2] + \
       [0x400] * 6 + [0x4000000] * 6 + [0] * 6 + [0xa00000] * 6


def load(path):
    """Runs of registers and tables, up to the first line of another set"""
    sets, regs, tables = [], {}, {}
    for line in open(path):
        words = line.split("#")[0].split()
        if not words:
            continue
        if words[0] == "set":
            regs, tables = {}, {}
            sets.append((regs, tables))
        elif words[0] == "reg":
            regs[int(words[1], 16)] = [int(w, 16) for w in words[2:]]
        else:
            tables[int(words[1], 16)] = [int(w, 16) for w in words[2:]]
    return sets or [(regs, tables)]


def write(regs, off, words):
    for start, run in regs.items():
        if start <= off and off + 4 * len(words) <= start + 4 * len(run):
            run[(off - start) // 4:(off - start) // 4 + len(words)] = words
            return
    raise SystemExit("register %#x is not in the state" % off)


def linearisation(regs, tables, black):
    """As on the VFE 4.6, at 12 bits: 8 knees from the black level up, slope 1,
    the last segment stretched to full scale. Two knees a word, the first one high"""
    knees = [[b] + [int(round(b + (4095 - b) / 8 * i)) for i in range(1, 8)] for b in black]
    words = [0]		# the first bank
    for k in knees:
        words += [k[i] << 16 | k[i + 1] for i in range(0, 8, 2)]
    write(regs, 0x37c, words)
    table = [0] * 4
    for seg in range(8):
        for k in knees:
            base, slope = k[seg] - k[0], 512
            if seg == 7:
                slope = int(round((4095 - base) * 512 / (4095 - k[7])))
            table.append(slope << 12 | base)
    tables[0x01] = table


def white_balance(regs, red, blue):
    """Gains at Q7, and the copies the demosaic works with"""
    r, b = int(round(red * 128)), int(round(blue * 128))
    write(regs, 0x428, [0x800080, 0x800080])
    write(regs, 0x58c, [b << 16 | 0x80, r])
    write(regs, 0x518, [1 << 31 | b << 15 | 9 << 9 | r,
                        int(round(128 / blue)) << 15 | int(round(128 / red))])


def phase(ratio):
    for reso in range(3, -1, -1):
        mult = int(ratio * (1 << (13 + reso)))
        if mult < 1 << 18:
            return mult | reso << 20
    return 0


def geometry(regs, w, h):
    """The words of libcamera's Base::writeGeometryVfe44()"""
    ceildiv = vfe46.ceildiv
    for i in range(3, -1, -1):
        sw = ceildiv(ceildiv(ceildiv(w, 16), 1 << i), 2)
        sh = ceildiv(ceildiv(ceildiv(h, 12), 1 << i), 2)
        bw, bh = sw << i, sh << i
        ow, oh = 16 * bw - w // 2, 12 * bh - h // 2
        if i == 0 or (sw >= 9 and sh >= 9 and ow < bw and oh < bh):
            break
    offx, offy = ow // 2, oh // 2
    dx, dy = (1 << 20) // sw, (1 << 13) // sh
    px, py = offx % sw, offy % sh
    write(regs, 0x404, [(bw - 1) | (bh - 1) << 9, dx & 0x1ffff | (dy & 0x3ff) << 20 | i << 30,
                        (sw - 1) | (sh - 1) << 9, 0, 0, 0,
                        offx // bw & 0x3f | (offy // bh & 0x3f) << 6 | px << 12 | py << 21,
                        py * dy & 0x1fff | (offx // sw & 7) << 16 | (offy // sh & 7) << 24])
    cw, ch = ceildiv(w, 12), ceildiv(h, 9)
    dw, dh = (1 << 15) // cw, (1 << 15) // ch
    write(regs, 0x980, [w | 320 << 16, phase(w / 320), 0, h | 240 << 16, phase(h / 240), 0, 1 << 12, 0,
                        dw | dw << 16, dh | dh << 16, cw, ch | ch << 16])
    write(regs, 0xab0, [w, h])
    bgw, bgh = min(w // 64, 512) & ~1, min(h // 48, 256) & ~1
    write(regs, 0x898, [0, (bgw - 1) | (bgh - 1) << 10 | 63 << 18 | 47 << 25])
    bfw, bfh = min(w // 15, 512) & ~1, min(h * 4 // 45, 512) & ~1
    write(regs, 0x8a4, [(w // 2 - 3 * bfw // 2) & ~1 | ((h // 2 - 3 * bfh // 2) & ~1) << 16,
                        (bfw - 1) | (bfh - 1) << 12 | 2 << 21 | 2 << 28])
    write(regs, 0x8bc, [0, (w // 2 - 1) | (h // 2 - 1) << 12])


def make_state(args):
    path, out, size, order, black, wb, mesh = args[:7]
    regs, tables = load(path)[0]
    w, h = map(int, size.split("x"))
    crop = [float(x) for x in args[7].split(",")] if len(args) > 7 else (0, 0, 1, 1)

    geometry(regs, w, h)
    linearisation(regs, tables, [int(x) for x in black.split(",")])
    white_balance(regs, *[float(x) for x in wb.split(",")])
    code = {"R": 0x9, "G": 0xc, "B": 0xa}
    a, b, c, d = (code[x] for x in order)
    write(regs, 0x438, [b << 4 | a, d << 4 | c])
    write(regs, 0x640, CONVERSION)
    write(regs, 0x694, HUES)
    tone = vfe46.tone_table(256, 12)
    tables.update({0x09: tone, 0x0b: tone, 0x0d: tone})
    tables[0x03], tables[0x04] = vfe46.shading_tables(vfe46.load_mesh(mesh), crop)
    regs2, tables2 = load(path.replace(".state", ".noise"))[0]
    regs.update(regs2)
    tables.update(tables2)

    # Every bank register points at the first one
    regs[0x400][0] &= ~(1 << 16)
    regs[0x638][0] = 0
    regs[0x978][0] &= ~(1 << 8)
    regs[0xa34][0] &= ~(1 << 3)

    recs = []
    for bank, words in sorted(tables.items()):
        recs += [[DMI32, 0x100 | b, words] for b in (bank, BANKS[bank])]
    recs += [[DMI64, 0x100 | b, [0] * 512] for b in (0x07, 0x08, 0x11)]
    recs += [[WRITE, off, words] for off, words in sorted(regs.items())]
    recs.append([MASK, 0x018, [MODULES, MODULES & ~BAYER_FILTER]])
    vfe46.save(out, VERSION, recs)


def make_noise(args):
    path, out = args[:2]
    sets = load(path)
    for i, n in enumerate(args[2:]):
        regs, tables = sets[int(n)]
        recs = [[DMI32, 0x100 | bank, words] for bank, words in sorted(tables.items())]
        recs += [[WRITE, off, words] for off, words in sorted(regs.items(), reverse=True)]
        vfe46.save("%s-%d.bin" % (out, i), VERSION, recs)


def main():
    if len(sys.argv) in (9, 10) and sys.argv[1] == "state":
        make_state(sys.argv[2:])
    elif len(sys.argv) > 4 and sys.argv[1] == "noise":
        make_noise(sys.argv[2:])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
