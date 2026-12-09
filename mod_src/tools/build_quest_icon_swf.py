"""
Generates a 100% original Scaleform GFx / AS3 vector mission icon
(VascoPioneerIcon.swf & VascoPioneerIcon.gfx) for ElSecretoDeVasco.esm.

Visual theme: Outpost Construction, Industry & Interplanetary Trade
- Centered at (0, 0) within [-26.0, +26.0] px (52x52 px inside Starfield's
  standard 54x54 factions.swf ColorIcon bounding box).
- Uses layered solid-RGBA DefineShape3 polygons inside a DefineSprite exported
  via SymbolClass ("VascoPioneerIcon") and AS3 DoABC MovieClip stub, matching
  official Starfield Creations single-icon SWF/GFX structure.
"""

from __future__ import annotations

import math
import shutil
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

MOD_ROOT = Path(__file__).resolve().parent
OUT_INTERFACE_DIR = MOD_ROOT / "assets" / "Interface"
SYMBOL_NAME = "VascoPioneerIcon"

# Match official ccsupmoonjumper.swf ABC bytecode, swapping only the exported class name.
# Original: 0x0f + b"CCSUPMoonJumper" (15 bytes) -> 0x10 + b"VascoPioneerIcon" (16 bytes)
_CCSUP_DOABC_BYTES = bytes.fromhex(
    "010000000010002e000000000c000f43435355504d6f6f6e4a756d706572"
    "0d666c6173682e646973706c6179094d6f766965436c6970064f626a656374"
    "0c666c6173682e6576656e74730f4576656e74446973706174636865720d"
    "446973706c61794f626a65637411496e7465726163746976654f626a656374"
    "16446973706c61794f626a656374436f6e7461696e657206537072697465"
    "051601160318021606000907010207020407010507040707020807020907"
    "020a07020b03000000000000000000000000000101020803000100000001"
    "02010104010003000101090a03d0304700000101010a0b06d030d0490047"
    "0000020201010927d0306500600330600430600530600630600730600830"
    "600230600258001d1d1d1d1d1d1d6801470000"
)


class BitWriter:
    """MSB-first SWF bitstream writer."""

    def __init__(self) -> None:
        self.buf = bytearray()
        self.cur = 0
        self.bitpos = 0

    def write_ub(self, val: int, nbits: int) -> None:
        for i in range(nbits - 1, -1, -1):
            self.cur = (self.cur << 1) | ((val >> i) & 1)
            self.bitpos += 1
            if self.bitpos == 8:
                self.buf.append(self.cur)
                self.cur = 0
                self.bitpos = 0

    def write_sb(self, val: int, nbits: int) -> None:
        mask = (1 << nbits) - 1
        self.write_ub(val & mask, nbits)

    def align(self) -> bytes:
        if self.bitpos > 0:
            self.buf.append(self.cur << (8 - self.bitpos))
            self.cur = 0
            self.bitpos = 0
        return bytes(self.buf)


def sbits_needed(values: Iterable[int]) -> int:
    max_b = 1
    for v in values:
        if v >= 0:
            b = v.bit_length() + 1
        else:
            b = (-v - 1).bit_length() + 1
        if b > max_b:
            max_b = b
    return max_b


def encode_rect_twips(xmin: int, xmax: int, ymin: int, ymax: int) -> bytes:
    nb = sbits_needed((xmin, xmax, ymin, ymax))
    bw = BitWriter()
    bw.write_ub(nb, 5)
    bw.write_sb(xmin, nb)
    bw.write_sb(xmax, nb)
    bw.write_sb(ymin, nb)
    bw.write_sb(ymax, nb)
    return bw.align()


def encode_tag(tag_code: int, payload: bytes) -> bytes:
    if len(payload) < 0x3F and tag_code not in (39,):
        return struct.pack("<H", (tag_code << 6) | len(payload)) + payload
    return struct.pack("<HI", (tag_code << 6) | 0x3F, len(payload)) + payload


def hex_rgba(hex_color: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def encode_define_shape3(
    shape_id: int,
    polygons_px: Sequence[Sequence[Tuple[float, float]]],
    rgba: Tuple[int, int, int, int],
) -> bytes:
    """
    Encode one or more closed polygons with a single solid RGBA fill style into DefineShape3 (tag 32).
    """
    polys_twips: List[List[Tuple[int, int]]] = []
    all_x: List[int] = []
    all_y: List[int] = []
    for poly in polygons_px:
        pts = [(int(round(x * 20.0)), int(round(y * 20.0))) for x, y in poly]
        # Remove consecutive duplicates
        cleaned: List[Tuple[int, int]] = []
        for pt in pts:
            if not cleaned or pt != cleaned[-1]:
                cleaned.append(pt)
        if len(cleaned) >= 3 and cleaned[-1] == cleaned[0]:
            cleaned.pop()
        if len(cleaned) < 3:
            continue
        polys_twips.append(cleaned)
        for x, y in cleaned:
            all_x.append(x)
            all_y.append(y)

    bounds = encode_rect_twips(min(all_x), max(all_x), min(all_y), max(all_y))
    r, g, b, a = rgba

    # FILLSTYLEARRAY (1 solid fill) + LINESTYLEARRAY (0) + NumFillBits=1, NumLineBits=0
    style_hdr = bytes([1, 0x00, r, g, b, a, 0, 0x10])

    bw = BitWriter()
    for pts in polys_twips:
        x0, y0 = pts[0]
        mbits = sbits_needed((x0, y0))
        # StyleChangeRecord: TypeFlag=0, NewStyles=0, LineStyle=0, FillStyle1=1, FillStyle0=0, MoveTo=1
        bw.write_ub(0, 1)
        bw.write_ub(0, 1)
        bw.write_ub(0, 1)
        bw.write_ub(1, 1)
        bw.write_ub(0, 1)
        bw.write_ub(1, 1)
        bw.write_ub(mbits, 5)
        bw.write_sb(x0, mbits)
        bw.write_sb(y0, mbits)
        bw.write_ub(1, 1)  # FillStyle1 = 1

        closed = pts + [pts[0]]
        for idx in range(len(pts)):
            cx, cy = closed[idx]
            nx, ny = closed[idx + 1]
            dx, dy = nx - cx, ny - cy
            if dx == 0 and dy == 0:
                continue
            nbits = max(2, sbits_needed((dx, dy)))
            bw.write_ub(1, 1)  # Edge
            bw.write_ub(1, 1)  # Straight
            bw.write_ub(nbits - 2, 4)
            bw.write_ub(1, 1)  # GeneralLineFlag
            bw.write_sb(dx, nbits)
            bw.write_sb(dy, nbits)

    # EndShapeRecord: 6 zero bits
    bw.write_ub(0, 6)
    shape_data = bw.align()
    return struct.pack("<H", shape_id) + bounds + style_hdr + shape_data


def arc_band_segments(
    cx: float,
    cy: float,
    r_in: float,
    r_out: float,
    deg_start: float,
    deg_end: float,
    steps: int = 16,
) -> List[List[Tuple[float, float]]]:
    """Build convex quad segments along a circular band to avoid self-intersecting rings."""
    quads: List[List[Tuple[float, float]]] = []
    for i in range(steps):
        t0 = math.radians(deg_start + (deg_end - deg_start) * (i / steps))
        t1 = math.radians(deg_start + (deg_end - deg_start) * ((i + 1) / steps))
        # Slight 0.3-deg overlap on internal joins prevents hairline AA seams between quads
        if i + 1 < steps:
            t1 += math.radians(0.35 if deg_end > deg_start else -0.35)
        p0 = (cx + r_out * math.cos(t0), cy + r_out * math.sin(t0))
        p1 = (cx + r_out * math.cos(t1), cy + r_out * math.sin(t1))
        p2 = (cx + r_in * math.cos(t1), cy + r_in * math.sin(t1))
        p3 = (cx + r_in * math.cos(t0), cy + r_in * math.sin(t0))
        quads.append([p0, p1, p2, p3])
    return quads


def regular_polygon(cx: float, cy: float, radius: float, sides: int, rot_deg: float) -> List[Tuple[float, float]]:
    pts = []
    for i in range(sides):
        a = math.radians(rot_deg + (360.0 / sides) * i)
        pts.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
    return pts


def star4_polygon(cx: float, cy: float, r_outer: float, r_inner: float) -> List[Tuple[float, float]]:
    pts = []
    for i in range(8):
        a = math.radians(-90.0 + 45.0 * i)
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def triangle_arrow_at(cx: float, cy: float, radius: float, angle_deg: float, tangent_sign: int) -> List[Tuple[float, float]]:
    """Triangular orbital trade arrowhead centered on radius at angle_deg."""
    a = math.radians(angle_deg)
    ax, ay = cx + radius * math.cos(a), cy + radius * math.sin(a)
    # Unit tangent in direction of travel
    tx = -math.sin(a) * tangent_sign
    ty = math.cos(a) * tangent_sign
    # Unit radial outward
    rx = math.cos(a)
    ry = math.sin(a)
    tip = (ax + tx * 4.4, ay + ty * 4.4)
    wing_out = (ax - tx * 2.2 + rx * 3.1, ay - ty * 2.2 + ry * 3.1)
    wing_in = (ax - tx * 2.2 - rx * 3.1, ay - ty * 2.2 - ry * 3.1)
    return [tip, wing_out, wing_in]


def rotated_rect(cx: float, cy: float, w: float, h: float, deg: float = 0.0) -> List[Tuple[float, float]]:
    hw, hh = w / 2.0, h / 2.0
    ca, sa = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    out = []
    for x, y in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)):
        out.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return out


def build_icon_layers() -> List[Tuple[str, Tuple[int, int, int, int], List[List[Tuple[float, float]]]]]:
    """
    Build original NASA-punk outpost construction + galactic trade emblem layers
    strictly within [-26.0, +26.0] px centered at (0, 0):
    1. Dark circular/octagonal backing plate (#121B26, alpha 235) for contrast
    2. Top-left -> Top-right Telemetry Cyan (#4ED4E8) trade orbit arc + arrowhead
    3. Bottom-right -> Bottom-left Starfield Gold (#F0B446) trade orbit arc + arrowhead
    4. Central Titanium White (#F1F4F8) modular outpost hexagon
    5. Dark inner recessed hexagon (#182433)
    6. Outpost radial structural struts (#4ED4E8)
    7. Constellation Coral-Amber (#E87A3E) four-point pioneer star / beacon
    8. Bright Gold (#F7CB5C) central trade/beacon core diamond + inner pin
    """
    layers: List[Tuple[str, Tuple[int, int, int, int], List[List[Tuple[float, float]]]]] = []

    # Layer 1: Subtle dark backing octagon
    layers.append((
        "backing_octagon",
        hex_rgba("#121B26", 232),
        [regular_polygon(0.0, 0.0, 25.5, 8, 22.5)],
    ))

    # Layer 2: Cyan upper orbital trade arc (clockwise from 205 deg -> 335 deg in screen Y-down!)
    cyan_polys = arc_band_segments(0.0, 0.0, 18.6, 22.0, 204.0, 336.0, steps=14)
    cyan_polys.append(triangle_arrow_at(0.0, 0.0, 20.3, 338.0, tangent_sign=1))
    layers.append(("trade_arc_cyan", hex_rgba("#4ED4E8"), cyan_polys))

    # Layer 3: Gold lower orbital trade arc (clockwise from 24 deg -> 156 deg)
    gold_polys = arc_band_segments(0.0, 0.0, 18.6, 22.0, 24.0, 156.0, steps=14)
    gold_polys.append(triangle_arrow_at(0.0, 0.0, 20.3, 158.0, tangent_sign=1))
    layers.append(("trade_arc_gold", hex_rgba("#F0B446"), gold_polys))

    # Layer 4: Outer modular outpost hexagon (point-top, Titanium White)
    layers.append((
        "outpost_hex_outer",
        hex_rgba("#F1F4F8"),
        [regular_polygon(0.0, 0.0, 15.2, 6, -90.0)],
    ))

    # Layer 5: Recessed outpost interior (deep slate)
    layers.append((
        "outpost_hex_inner",
        hex_rgba("#182433"),
        [regular_polygon(0.0, 0.0, 11.4, 6, -90.0)],
    ))

    # Layer 6: Outpost structural docking / cargo nodes on N/S/E/W + diagonal connectors
    struts = [
        rotated_rect(-14.6, 0.0, 5.2, 2.2, 0.0),
        rotated_rect(14.6, 0.0, 5.2, 2.2, 0.0),
        rotated_rect(0.0, -15.8, 3.0, 3.0, 0.0),
        rotated_rect(0.0, 15.8, 3.0, 3.0, 0.0),
    ]
    layers.append(("outpost_dock_nodes", hex_rgba("#4ED4E8"), struts))

    # Layer 7: Central Pioneer Beacon 4-point star (Coral-Amber)
    layers.append((
        "pioneer_beacon_star",
        hex_rgba("#E87A3E"),
        [star4_polygon(0.0, 0.0, 9.4, 3.2)],
    ))

    # Layer 8: Inner trade-link core diamond (Gold)
    layers.append((
        "pioneer_core_diamond",
        hex_rgba("#F7CB5C"),
        [regular_polygon(0.0, 0.0, 3.9, 4, 0.0)],
    ))

    return layers


def build_doabc_for_symbol(symbol_name: str) -> bytes:
    old_token = bytes([len("CCSUPMoonJumper")]) + b"CCSUPMoonJumper"
    new_bytes = symbol_name.encode("utf-8")
    new_token = bytes([len(new_bytes)]) + new_bytes
    assert old_token in _CCSUP_DOABC_BYTES
    return _CCSUP_DOABC_BYTES.replace(old_token, new_token, 1)


def generate_swf_and_gfx() -> Tuple[Path, Path]:
    layers = build_icon_layers()

    # Exact 14-byte timeline header from ccsupmoonjumper.swf (0..1920 x 0..1080, 30fps, 1 frame)
    timeline_hdr = bytes.fromhex("8800012c0000002a3000001e0100")

    tags: List[bytes] = []
    # Tag 69 FileAttributes (AS3=1)
    tags.append(encode_tag(69, bytes.fromhex("08000000")))
    # Tag 9 SetBackgroundColor
    tags.append(encode_tag(9, bytes.fromhex("252525")))
    # Tag 86 DefineSceneAndFrameLabelData ("Scene 1")
    tags.append(encode_tag(86, bytes.fromhex("01005363656e6520310000")))

    # DefineShape3 per layer (IDs 1..N)
    shape_ids: List[int] = []
    for idx, (_, rgba, polys) in enumerate(layers, start=1):
        payload = encode_define_shape3(idx, polys, rgba)
        tags.append(encode_tag(32, payload))
        shape_ids.append(idx)

    # DefineSprite (ID = N + 1) stacking all shapes at (0, 0)
    sprite_id = len(layers) + 1
    sprite_body = bytearray(struct.pack("<HH", sprite_id, 1))
    for depth, sid in enumerate(shape_ids, start=1):
        # PlaceObject2: HasCharacter(0x02) | HasMatrix(0x04), depth, charId, identity matrix 0x00
        po2 = struct.pack("<BHHB", 0x06, depth, sid, 0x00)
        sprite_body.extend(encode_tag(26, po2))
    sprite_body.extend(encode_tag(1, b""))  # ShowFrame
    sprite_body.extend(encode_tag(0, b""))  # End
    tags.append(encode_tag(39, bytes(sprite_body)))

    # Place sprite on stage at (960, 540) for standalone viewing (LoadSymbol uses getDefinitionByName)
    stage_po2 = struct.pack("<BHH", 0x06, 1, sprite_id) + bytes.fromhex("1c8c296e20")
    tags.append(encode_tag(26, stage_po2))

    # Tag 82 DoABC
    tags.append(encode_tag(82, build_doabc_for_symbol(SYMBOL_NAME)))

    # Tag 76 SymbolClass
    sym_payload = struct.pack("<HH", 1, sprite_id) + SYMBOL_NAME.encode("utf-8") + b"\x00"
    tags.append(encode_tag(76, sym_payload))

    # Tag 1 ShowFrame + Tag 0 End
    tags.append(encode_tag(1, b""))
    tags.append(encode_tag(0, b""))

    swf_body = timeline_hdr + b"".join(tags)
    swf_uncomp_len = 8 + len(swf_body)

    # Scaleform tag 1000 (ExporterInfo) prepended to .gfx matching official Bethesda creations .gfx
    exporter_payload = (
        bytes.fromhex("0104000000000e0000")
        + bytes([len(SYMBOL_NAME)])
        + SYMBOL_NAME.encode("utf-8")
        + b"\x00\x00"
    )
    gfx_body = timeline_hdr + encode_tag(1000, exporter_payload) + b"".join(tags)
    gfx_uncomp_len = 8 + len(gfx_body)

    OUT_INTERFACE_DIR.mkdir(parents=True, exist_ok=True)
    swf_path = OUT_INTERFACE_DIR / f"{SYMBOL_NAME}.swf"
    gfx_path = OUT_INTERFACE_DIR / f"{SYMBOL_NAME}.gfx"

    swf_bytes = b"CWS\x0c" + struct.pack("<I", swf_uncomp_len) + zlib.compress(swf_body, 9)
    gfx_bytes = b"GFX\x0c" + struct.pack("<I", gfx_uncomp_len) + gfx_body

    swf_path.write_bytes(swf_bytes)
    gfx_path.write_bytes(gfx_bytes)
    return swf_path, gfx_path


def validate_swf_or_gfx(path: Path) -> None:
    raw = path.read_bytes()
    magic = raw[:3]
    ver = raw[3]
    declared_len = struct.unpack_from("<I", raw, 4)[0]
    if magic not in (b"CWS", b"GFX", b"FWS") or ver != 12:
        raise RuntimeError(f"{path.name}: header invalido ({magic!r}, v{ver})")
    body = zlib.decompress(raw[8:]) if magic == b"CWS" else raw[8:]
    if 8 + len(body) != declared_len:
        raise RuntimeError(f"{path.name}: longitud declarada {declared_len} != real {8 + len(body)}")

    nbits = body[0] >> 3
    pos = (5 + 4 * nbits + 7) // 8 + 4
    shapes = {}
    symbols = {}
    has_abc_sym = False
    has_tag_1000 = False
    while pos + 2 <= len(body):
        tl = struct.unpack_from("<H", body, pos)[0]
        pos += 2
        tc = tl >> 6
        tlen = tl & 0x3F
        if tlen == 0x3F:
            tlen = struct.unpack_from("<I", body, pos)[0]
            pos += 4
        td = body[pos : pos + tlen]
        pos += tlen
        if tc == 1000:
            has_tag_1000 = SYMBOL_NAME.encode("utf-8") in td
        elif tc == 32:
            cid = struct.unpack_from("<H", td, 0)[0]
            # Verify bounds within [-27, +27]
            nb = td[2] >> 3
            bp = 2 * 8 + 5
            vals = []
            for _ in range(4):
                v = 0
                for _ in range(nb):
                    v = (v << 1) | ((td[bp >> 3] >> (7 - (bp & 7))) & 1)
                    bp += 1
                if v & (1 << (nb - 1)):
                    v -= 1 << nb
                vals.append(v / 20.0)
            xmin, xmax, ymin, ymax = vals
            if xmin < -27.0 or xmax > 27.0 or ymin < -27.0 or ymax > 27.0:
                raise RuntimeError(f"{path.name}: DefineShape3 {cid} excede [-27,+27]: {vals}")
            shapes[cid] = vals
        elif tc == 76:
            cnt = struct.unpack_from("<H", td, 0)[0]
            p = 2
            for _ in range(cnt):
                cid = struct.unpack_from("<H", td, p)[0]
                p += 2
                end = td.index(b"\x00", p)
                symbols[cid] = td[p:end].decode("utf-8")
                p = end + 1
        elif tc == 82:
            has_abc_sym = SYMBOL_NAME.encode("utf-8") in td
        if tc == 0:
            break

    if SYMBOL_NAME not in symbols.values() or not has_abc_sym:
        raise RuntimeError(f"{path.name}: SymbolClass o DoABC no exportan {SYMBOL_NAME}")
    if magic == b"GFX" and not has_tag_1000:
        raise RuntimeError(f"{path.name}: falta tag 1000 ExporterInfo en .gfx")
    print(
        f"[ICON OK] {path.name}: {magic.decode()} v{ver}, {len(raw)} bytes, "
        f"{len(shapes)} DefineShape3 layers, SymbolClass={symbols}"
    )


def patch_missionmenu_creations_icon() -> None:
    """
    Patch QuestUtils.ShowFactionIcon in vanilla missionmenu.swf & missionmenu_lrg.swf
    so custom Creation/Mod quests with strFactionIconName != '' always seek Icons_mc
    to frame 'Creations' (which houses CreationsFactionHolder_mc), fixing the vanilla
    bug where Starfield.exe sends an out-of-range iFaction >= 10 -> frame 'None' (alpha=0).
    """
    old_seq = bytes.fromhex("5dca07d1d246ca0702")
    tail_seq = bytes.fromhex("6206120800002cf50b82100300002c0182a04f800a016205120800006205d3d34f810a0247")
    new_seq = bytes.fromhex("2cfe0b020202020202")
    assert len(old_seq) == len(new_seq) == 9

    archive2 = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Starfield\Tools\Archive2\Archive2.exe")
    iface_ba2 = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Starfield\Data\Starfield - Interface.ba2")
    scratch_iface = Path(
        r"C:\Users\educa\.gemini\antigravity\brain\761558cd-b5bc-475e-8325-4752ce94e98e\scratch\ui_inspect\interface"
    )

    with tempfile.TemporaryDirectory() as tmpdir_str:
        tmpdir = Path(tmpdir_str)
        src_dir: Path | None = None
        if archive2.is_file() and iface_ba2.is_file():
            res = subprocess.run(
                [
                    str(archive2),
                    str(iface_ba2),
                    f"-extract={tmpdir}",
                    "-includeFilters=missionmenu(_lrg)?\\.swf$",
                    "-q",
                ],
                capture_output=True,
                text=True,
            )
            if res.returncode == 0 and (tmpdir / "interface" / "missionmenu.swf").is_file():
                src_dir = tmpdir / "interface"
        if src_dir is None and (scratch_iface / "missionmenu.swf").is_file() and (scratch_iface / "missionmenu_lrg.swf").is_file():
            src_dir = scratch_iface
        if src_dir is None:
            raise RuntimeError("No se encontraron missionmenu.swf / missionmenu_lrg.swf para parchear QuestUtils.ShowFactionIcon.")

        OUT_INTERFACE_DIR.mkdir(parents=True, exist_ok=True)
        full_old = old_seq + tail_seq
        full_new = new_seq + tail_seq

        for fname in ("missionmenu.swf", "missionmenu_lrg.swf"):
            raw = (src_dir / fname).read_bytes()
            magic = raw[:3]
            ver = raw[3]
            declared_len = struct.unpack_from("<I", raw, 4)[0]
            body = zlib.decompress(raw[8:]) if magic == b"CWS" else raw[8:]
            if 8 + len(body) != declared_len:
                raise RuntimeError(f"{fname}: longitud inesperada ({8 + len(body)} != {declared_len})")

            hits = body.count(full_old)
            if hits != 1:
                raise RuntimeError(f"{fname}: patron QuestUtils.ShowFactionIcon encontrado {hits} veces (esperado 1)")

            patched_body = body.replace(full_old, full_new, 1)
            assert len(patched_body) == len(body)
            out_bytes = b"CWS" + bytes([ver]) + struct.pack("<I", 8 + len(patched_body)) + zlib.compress(patched_body, 9)
            out_path = OUT_INTERFACE_DIR / fname
            out_path.write_bytes(out_bytes)

            # Verify round-trip
            chk = out_path.read_bytes()
            chk_decl = struct.unpack_from("<I", chk, 4)[0]
            chk_body = zlib.decompress(chk[8:])
            if 8 + len(chk_body) != chk_decl or chk_body.count(full_new) != 1 or chk_body.count(full_old) != 0:
                raise RuntimeError(f"{fname}: verificacion post-parcheo fallida")
            print(f"[PATCH OK] {fname}: {len(out_bytes)} bytes (ShowFactionIcon -> 'Creations' frame verified)")


def render_preview_png(out_png: Path) -> None:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("[PREVIEW] Pillow no instalado; omitiendo PNG.")
        return

    layers = build_icon_layers()
    W, H = 640, 360
    img = Image.new("RGBA", (W, H), (20, 28, 38, 255))
    draw = ImageDraw.Draw(img)

    # Left panel: large 260x260 zoomed preview (5x scale of 52x52)
    cx_big, cy_big, scale_big = 200, 180, 4.8
    # Reference 54x54 Starfield bounding box frame
    half = 27.0 * scale_big
    draw.rectangle([cx_big - half, cy_big - half, cx_big + half, cy_big + half], outline=(62, 82, 102, 255), width=2)
    for _, rgba, polys in layers:
        for poly in polys:
            pts = [(cx_big + x * scale_big, cy_big + y * scale_big) for x, y in poly]
            draw.polygon(pts, fill=rgba)

    # Right panel: actual 1:1 54x54 preview inside simulated MissionMenu row & header
    draw.rectangle([380, 70, 610, 145], fill=(28, 39, 53, 255), outline=(72, 95, 118, 255), width=1)
    cx_1x, cy_1x = 418, 107
    for _, rgba, polys in layers:
        for poly in polys:
            pts = [(cx_1x + x, cy_1x + y) for x, y in poly]
            draw.polygon(pts, fill=rgba)
    draw.text((456, 95), "El secreto de Vasco", fill=(240, 244, 248, 255))
    draw.text((456, 113), "PROTOCOLO PIONERO", fill=(92, 214, 229, 255))

    # Bottom right: 2x preview on lighter slate header
    draw.rectangle([380, 180, 610, 290], fill=(35, 48, 64, 255), outline=(72, 95, 118, 255), width=1)
    cx_2x, cy_2x, s2 = 435, 235, 1.5
    for _, rgba, polys in layers:
        for poly in polys:
            pts = [(cx_2x + x * s2, cy_2x + y * s2) for x, y in poly]
            draw.polygon(pts, fill=rgba)
    draw.text((490, 220), "Icono SWF/GFX", fill=(240, 244, 248, 255))
    draw.text((490, 238), "54x54 centrado", fill=(240, 180, 70, 255))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    print(f"[PREVIEW PNG] {out_png}")


if __name__ == "__main__":
    swf_p, gfx_p = generate_swf_and_gfx()
    validate_swf_or_gfx(swf_p)
    validate_swf_or_gfx(gfx_p)
    patch_missionmenu_creations_icon()
    preview_path = Path(
        r"C:\Users\educa\.gemini\antigravity\brain\761558cd-b5bc-475e-8325-4752ce94e98e\scratch\vasco_pioneer_icon_preview.png"
    )
    render_preview_png(preview_path)
