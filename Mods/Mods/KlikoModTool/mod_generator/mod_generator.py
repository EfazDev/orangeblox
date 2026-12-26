from __future__ import annotations
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.basePen import BasePen
from PIL import Image
import concurrent.futures
import functools
import pyclipper
import shutil
import typing
import logging
import tempfile
import PyKits
import numpy as np
import math
import json
import re
import os

class ModGeneratorError(Exception): pass
class ImageSetsNotFoundError(ModGeneratorError): pass
class ImageSetDataNotFoundError(ModGeneratorError): pass

DEF_BLOCK = frozenset({".notdef", "space", "base_icon", ".null"})
IMAGESET_IMG_NAME: str = "img_set_1x_1.png"
IMAGESET_LUA_NAME: str = "GetImageSetData.lua"
BUILDERFONT_ICON_NAME: str = "BuilderIcons-Regular.ttf"
BUILDERFONT_FILLED_ICON_NAME: str = "BuilderIcons-Filled.ttf"
CONTOUR_CACHE: dict[str, list[list[tuple]]] = {}
SUB_GLYPH_CACHE: dict[str, str] = {}
CUR_PATH = os.path.dirname(os.path.abspath(__file__))
CUR_PATH_CLASS = Path(CUR_PATH)
SUPPORTED_FILETYPES: list[str] = [".png"]
IMAGE_CACHE: dict[str, Image.Image] = {}
CPAL_LIMIT = 65535
PROGRESS_BAR = PyKits.ProgressBar()
REQUESTS = PyKits.request()
PIP = PyKits.pip()
_BASE_GRADIENT_CACHE: dict[tuple[int, int, int, str], tuple[np.ndarray, float, float]] = {}
_GRADIENT_RGB_CACHE: dict[tuple, np.ndarray] = {}
_LOGO_ARRAY_CACHE: dict[tuple[str, tuple[int, int]], np.ndarray] = {}
_NATIVE_IMAGE_RUNS_CACHE: dict[tuple[str, int], tuple[int, int, list[tuple[int, int, int]], dict[str, list[tuple[int, int, int]]]]] = {}
_NATIVE_CONTOUR_CACHE: dict[tuple, dict[str, list[list[tuple[float, float]]]]] = {}
_OLD_ICONS_BASE_CACHE: dict[str, str] | None = None
_RADIAL_UNIT_OUTER: tuple[tuple[float, float], ...] = tuple((math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(0, 360, 5))
_RADIAL_UNIT_INNER: tuple[tuple[float, float], ...] = _RADIAL_UNIT_OUTER[::-1]
_CONIC_UNIT: tuple[tuple[float, float], ...] = tuple((math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(365))
_IMAGE_SIZE_RE = re.compile(r"function make_assets_(\dx)\(\).*?(\{.*?\}) end", re.DOTALL)
_ICON_DATA_RE = re.compile(r"\['([^']+)'\] = \{ ImageRectOffset = Vector2\.new\((\d+), (\d+)\), ImageRectSize = Vector2\.new\((\d+), (\d+)\), ImageSet = '([^']+)' \}")
logging.getLogger("fontTools").setLevel(logging.CRITICAL + 1)

@functools.lru_cache(maxsize=4096)
def _hex_to_rgb_tuple(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
@functools.lru_cache(maxsize=512)
def _cached_path_exists(path: str) -> bool: return os.path.exists(path)
class DecomposingRecordingPen(BasePen):
    def __init__(self, glyphSet):
        super().__init__(glyphSet)
        self.value = []
    def _moveTo(self, pt): self.value.append(("moveTo", (pt,)))
    def _lineTo(self, pt): self.value.append(("lineTo", (pt,)))
    def _curveToOne(self, pt1, pt2, pt3): self.value.append(("curveTo", (pt1, pt2, pt3)))
    def _qCurveToOne(self, pt1, pt2): self.value.append(("qCurveTo", (pt1, pt2)))
    def _closePath(self): self.value.append(("closePath", ()))
    def _endPath(self): self.value.append(("endPath", ()))
class _PolygonPen(BasePen):
    "Samples glyph outlines into polygon contours without recording tuples."
    def __init__(self, glyphSet, error_threshold: float = 1.0):
        super().__init__(glyphSet)
        self.thresh_sq = error_threshold * error_threshold
        self.contours: list[list[tuple[float, float]]] = []
        self.current: list[tuple[float, float]] = []
    def reset(self) -> None:
        self.contours = []
        self.current = []
    def _commit(self) -> None:
        cur = self.current
        if len(cur) >= 3:
            if cur[0] != cur[-1]: cur.append(cur[0])
            self.contours.append(cur)
        self.current = []
    def _moveTo(self, pt):
        self._commit()
        self.current = [pt]
    def _lineTo(self, pt): self.current.append(pt)
    def _qCurveToOne(self, pt1, pt2):
        if self.current: _sample_quad_into(self.current[-1], pt1, pt2, self.thresh_sq, self.current)
    def _curveToOne(self, pt1, pt2, pt3):
        if self.current: _sample_cubic_into(self.current[-1], pt1, pt2, pt3, self.thresh_sq, self.current)
    def _closePath(self): self._commit()
    def _endPath(self): self._commit()
def _rotate_point(x: float, y: float, cx: float, cy: float, angle_deg: float) -> tuple[float, float]:
    if angle_deg % 360 == 0: return x, y
    rad = math.radians(angle_deg)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    dx, dy = x - cx, y - cy
    return cos_a * dx - sin_a * dy + cx, sin_a * dx + cos_a * dy + cy
def _get_dist_sq(pt, a, b) -> float:
    ax, ay = a
    dx = b[0] - ax
    dy = b[1] - ay
    px = pt[0] - ax
    py = pt[1] - ay
    l2 = dx * dx + dy * dy
    if l2 == 0.0: return px * px + py * py
    t = (px * dx + py * dy) / l2
    if t < 0.0: t = 0.0
    elif t > 1.0: t = 1.0
    rx = px - t * dx
    ry = py - t * dy
    return rx * rx + ry * ry
def _sample_quad_into(p0, p1, p2, thresh_sq: float, out: list) -> None:
    if _get_dist_sq(p1, p0, p2) < thresh_sq:
        out.append(p2)
        return
    p0x, p0y = p0
    p1x, p1y = p1
    p2x, p2y = p2
    q0x, q0y = (p0x + p1x) * 0.5, (p0y + p1y) * 0.5
    q1x, q1y = (p1x + p2x) * 0.5, (p1y + p2y) * 0.5
    m = ((q0x + q1x) * 0.5, (q0y + q1y) * 0.5)
    _sample_quad_into(p0, (q0x, q0y), m, thresh_sq, out)
    _sample_quad_into(m, (q1x, q1y), p2, thresh_sq, out)
def _sample_cubic_into(p0, p1, p2, p3, thresh_sq: float, out: list) -> None:
    if _get_dist_sq(p1, p0, p3) < thresh_sq and _get_dist_sq(p2, p0, p3) < thresh_sq:
        out.append(p3)
        return
    p0x, p0y = p0
    p1x, p1y = p1
    p2x, p2y = p2
    p3x, p3y = p3
    q0x, q0y = (p0x + p1x) * 0.5, (p0y + p1y) * 0.5
    q1x, q1y = (p1x + p2x) * 0.5, (p1y + p2y) * 0.5
    q2x, q2y = (p2x + p3x) * 0.5, (p2y + p3y) * 0.5
    r0x, r0y = (q0x + q1x) * 0.5, (q0y + q1y) * 0.5
    r1x, r1y = (q1x + q2x) * 0.5, (q1y + q2y) * 0.5
    m = ((r0x + r1x) * 0.5, (r0y + r1y) * 0.5)
    _sample_cubic_into(p0, (q0x, q0y), (r0x, r0y), m, thresh_sq, out)
    _sample_cubic_into(m, (r1x, r1y), (q2x, q2y), p3, thresh_sq, out)
def _adaptive_quad_sample(p0, p1, p2, error_threshold=1.0):
    out = [p0]
    _sample_quad_into(p0, p1, p2, error_threshold * error_threshold, out)
    return out
def _adaptive_cubic_sample(p0, p1, p2, p3, error_threshold=1.0):
    out = [p0]
    _sample_cubic_into(p0, p1, p2, p3, error_threshold * error_threshold, out)
    return out
def _append_qcurve(result: list, start: tuple, pts: list) -> None:
    if not pts: return
    n_off = len(pts) - 1
    end = pts[-1]
    if n_off == 0:
        result.append(end)
        return
    if n_off == 1:
        _sample_quad_into(start, pts[0], end, 1.0, result)
        return
    cur = start
    for i in range(n_off):
        off = pts[i]
        if i < n_off - 1:
            nxt_off = pts[i + 1]
            nxt = ((off[0] + nxt_off[0]) * 0.5, (off[1] + nxt_off[1]) * 0.5)
        else: nxt = end
        _sample_quad_into(cur, off, nxt, 1.0, result)
        cur = nxt
def _recording_to_polygons(recording: list) -> list[list[tuple]]:
    contours, current = [], []
    def _commit_contour():
        if len(current) >= 3:
            if current[0] != current[-1]: current.append(current[0])
            contours.append(list(current))
    for op, args in recording:
        if op == "moveTo": _commit_contour(); current = [args[0]]
        elif op == "lineTo": current.append(args[0])
        elif op == "qCurveTo" and current: _append_qcurve(current, current[-1], args)
        elif op == "curveTo" and current: _sample_cubic_into(current[-1], args[0], args[1], args[2], 1.0, current)
        elif op in ("closePath", "endPath"): _commit_contour(); current = []
    _commit_contour()
    return contours
def _clip_contours_to_shape(scaled_contours: list[list[tuple]], scaled_clip_paths: list[list[tuple]], pc: pyclipper.Pyclipper | None = None) -> list[list[tuple]]:
    if not scaled_contours or not scaled_clip_paths: return []
    if pc is None: pc = pyclipper.Pyclipper()
    else: pc.Clear()
    pc.AddPaths(scaled_contours, pyclipper.PT_SUBJECT, True)
    pc.AddPaths(scaled_clip_paths, pyclipper.PT_CLIP, True)
    try:
        solution = pc.Execute(pyclipper.CT_INTERSECTION, pyclipper.PFT_EVENODD, pyclipper.PFT_EVENODD)
        SCALE = 100.0
        return [[(pt[0] / SCALE, pt[1] / SCALE) for pt in poly] for poly in solution if len(poly) >= 3]
    except pyclipper.ClipperException: return []
def _write_sub_glyph(
    icon_name: str,
    band_ind: typing.Union[int, str],
    contours: list[list[tuple]],
    font: TTFont,
    glyf_table,
    orig_aw: int,
    pen: TTGlyphPen | None = None,
    direct_glyf_insert: bool = False
) -> str | None:
    int_contours = []
    SCALE = 100.0
    for poly in contours:
        scaled_poly = [(int(px * SCALE), int(py * SCALE)) for px, py in poly]
        cleaned = pyclipper.CleanPolygon(scaled_poly, distance=20)
        if not cleaned or len(cleaned) < 3: continue
        xs = [pt[0] for pt in cleaned]
        if max(xs) - min(xs) < 300: continue
        ys = [pt[1] for pt in cleaned]
        if max(ys) - min(ys) < 300: continue
        if abs(pyclipper.Area(cleaned)) < 25000.0: continue
        int_contours.append([(pt[0] / SCALE, pt[1] / SCALE) for pt in cleaned])
    if not int_contours: return None
    fast_tuple = tuple(tuple(poly) for poly in int_contours)
    cache_key = f"{orig_aw}_{hash(fast_tuple)}"
    if cache_key in SUB_GLYPH_CACHE: return SUB_GLYPH_CACHE[cache_key]
    if pen is None: pen = TTGlyphPen(None)
    for poly in int_contours:
        pen.moveTo(poly[0])
        for pt in poly[1:]: pen.lineTo(pt)
        pen.closePath()
    sub_name = f"{icon_name}.g{band_ind}"
    sub_glyph = pen.glyph()
    sub_glyph.recalcBounds(glyf_table)
    if direct_glyf_insert: glyf_table.glyphs[sub_name] = sub_glyph
    else: glyf_table[sub_name] = sub_glyph
    font["hmtx"].metrics[sub_name] = (orig_aw, int(getattr(sub_glyph, "xMin", 0)))
    SUB_GLYPH_CACHE[cache_key] = sub_name
    return sub_name
def _resolve_icon_colors(icon_name: str, colors_config: dict | list) -> list[str] | None:
    if isinstance(colors_config, list): return colors_config
    if isinstance(colors_config, dict):
        for key in (icon_name, "_" + icon_name, "_font", "*"):
            val = colors_config.get(key)
            if isinstance(val, list) and all(isinstance(v, str) for v in val): return val
            elif isinstance(val, dict):
                c = val.get("colors")
                if c and all(isinstance(v, str) for v in c): return c
    return None
def _resolve_mask_type(file_name: str, colors_config: dict | list, old_icons: dict):
    mask_level = "none"
    if "mask-" in file_name: mask_level = "basic"
    elif "mask2-" in file_name: mask_level = "alpha"
    elif "whiteout-" in file_name: mask_level = "whiteout"
    if isinstance(colors_config, dict) and colors_config.get("_old_icons") is True and isinstance(old_icons.get(file_name), str): mask_level = "whiteout"
    return mask_level
def _resolve_icon_image(icon_name: str, colors_config: dict | list, old_icons: dict) -> tuple[str, str | None]:
    if not isinstance(colors_config, dict): return _resolve_mask_type(icon_name, colors_config, old_icons), None
    for key in (icon_name, "_" + icon_name, "_font"):
        val = colors_config.get(key)
        if isinstance(val, str): return _resolve_mask_type(key, colors_config, old_icons), val
    if colors_config.get("_old_icons") is True and isinstance(old_icons.get(icon_name), str): return "whiteout", old_icons[icon_name]
    star = colors_config.get("*")
    return _resolve_mask_type(icon_name, colors_config, old_icons), star if isinstance(star, str) else None
def _get_outline_contours(icon_name: str, font: TTFont, glyph_set=None, poly_pen: _PolygonPen | None = None) -> list[list[tuple]]:
    if glyph_set is None: glyph_set = font.getGlyphSet()
    if icon_name not in glyph_set: return []
    if poly_pen is None: poly_pen = _PolygonPen(glyph_set)
    else: poly_pen.reset()
    try:
        glyph_set[icon_name].draw(poly_pen)
        poly_pen._commit()
    except Exception: return []
    return poly_pen.contours
def _get_image_contours(image_path: str, units: int, icon_name: str, glyf_table) -> list[list[tuple]]:
    cache_key = f"{image_path}_{units}"
    if cache_key in CONTOUR_CACHE: return CONTOUR_CACHE[cache_key]
    try:
        with Image.open(image_path, formats=("PNG",)) as img:
            img = img.convert("RGBA")
            orig_w, orig_h = img.size
            tar_size = 128 if max(orig_w, orig_h) < 128 else 256
            img.thumbnail((tar_size, tar_size), resample=Image.Resampling.LANCZOS)
            arr = np.array(img)
    except Exception: return []
    h, w = arr.shape[:2]
    og = glyf_table.get(icon_name)
    x_min, y_max, bbox_w, bbox_h = (
        (float(og.xMin), float(og.yMax), float(og.xMax - og.xMin), float(og.yMax - og.yMin))
        if og and hasattr(og, "xMin")
        else (0.0, float(units), float(units), float(units))
    )
    scale = min(max(1.0, bbox_w) / max(1, w), max(1.0, bbox_h) / max(1, h))
    top_x, top_y = x_min + (bbox_w - (w * scale)) / 2.0, y_max - (bbox_h - (h * scale)) / 2.0
    contours = []
    opaque_mask = arr[..., 3] >= 80
    for py in range(h):
        row = opaque_mask[py]
        if not row.any(): continue
        changes = (np.where(row[:-1] != row[1:])[0] + 1).tolist()
        starts = [0] + changes
        ends = changes + [w]
        fy_bot, fy_top = top_y - (py + 1) * scale - 0.5, top_y - py * scale + 0.5
        for st, en in zip(starts, ends):
            if row[st]:
                x0, x1 = top_x + st * scale, top_x + en * scale + 0.5
                contours.append([(x0, fy_bot), (x1, fy_bot), (x1, fy_top), (x0, fy_top)])
    if not contours: return []
    pc = pyclipper.Pyclipper()
    SCALE = 100.0
    pc.AddPaths([[(int(x * SCALE), int(y * SCALE)) for x, y in poly] for poly in contours], pyclipper.PT_SUBJECT, True)
    try:
        result = [[(pt[0] / SCALE, pt[1] / SCALE) for pt in p] for p in pc.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)]
        CONTOUR_CACHE[cache_key] = result
        return result
    except Exception: return contours
def _extract_quantized_image_runs(image_path: str, max_colors: int) -> tuple[int, int, list[tuple[int, int, int]], dict[str, list[tuple[int, int, int]]]] | None:
    cache_key = (image_path, max_colors)
    if cache_key in _NATIVE_IMAGE_RUNS_CACHE: return _NATIVE_IMAGE_RUNS_CACHE[cache_key]
    try:
        with Image.open(image_path, formats=("PNG",)) as img:
            img = img.convert("RGBA")
            orig_w, orig_h = img.size
            tar_size = 128 if max(orig_w, orig_h) < 128 else 256
            img.thumbnail((tar_size, tar_size), resample=Image.Resampling.LANCZOS)
            alpha = img.getchannel("A").point(lambda p: 255 if p >= 128 else 0)
            img.putalpha(alpha)
            rgb = img.convert("RGB").quantize(
                colors=max_colors,
                method=Image.Quantize.FASTOCTREE,
                dither=Image.Dither.NONE
            )
            img = rgb.convert("RGBA")
            img.putalpha(alpha)
            arr = np.array(img)
    except Exception: return None
    h, w = arr.shape[:2]
    opaque_mask = arr[..., 3] >= 80
    packed_rgb = (arr[..., 0].astype(np.uint32) << 16) | (arr[..., 1].astype(np.uint32) << 8) | arr[..., 2].astype(np.uint32)
    packed_rgb[~opaque_mask] = 0xFFFFFFFF
    opaque_runs: list[tuple[int, int, int]] = []
    int_color_runs: dict[int, list[tuple[int, int, int]]] = {}
    for py in range(h):
        o_row = opaque_mask[py]
        if not o_row.any(): continue
        o_changes = (np.where(o_row[:-1] != o_row[1:])[0] + 1).tolist()
        for st, en in zip([0] + o_changes, o_changes + [w]):
            if o_row[st]: opaque_runs.append((py, st, en))
        row = packed_rgb[py]
        changes = (np.where(row[:-1] != row[1:])[0] + 1).tolist()
        for st, en in zip([0] + changes, changes + [w]):
            val = int(row[st])
            if val != 0xFFFFFFFF:
                if val not in int_color_runs: int_color_runs[val] = []
                int_color_runs[val].append((py, st, en))
    color_runs = {
        f"#{val >> 16:02x}{(val >> 8) & 0xFF:02x}{val & 0xFF:02x}": runs
        for val, runs in int_color_runs.items()
    }
    res = (w, h, opaque_runs, color_runs)
    _NATIVE_IMAGE_RUNS_CACHE[cache_key] = res
    return res
def _get_native_color_contours(image_path: str, units: int, icon_name: str, glyf_table, max_colors: int=64) -> dict[str, list[list[tuple]]]:
    extracted = _extract_quantized_image_runs(image_path, max_colors)
    if not extracted: return {}
    w, h, opaque_runs, color_runs = extracted
    if not opaque_runs or not color_runs: return {}
    og = glyf_table.get(icon_name)
    x_min, y_max, bbox_w, bbox_h = (
        (float(og.xMin), float(og.yMax), float(og.xMax - og.xMin), float(og.yMax - og.yMin))
        if og and hasattr(og, "xMin")
        else (0.0, float(units), float(units), float(units))
    )
    contour_cache_key = (image_path, max_colors, x_min, y_max, bbox_w, bbox_h)
    if contour_cache_key in _NATIVE_CONTOUR_CACHE: return _NATIVE_CONTOUR_CACHE[contour_cache_key]
    scale = min(max(1.0, bbox_w) / max(1, w), max(1.0, bbox_h) / max(1, h))
    top_x, top_y = x_min + (bbox_w - (w * scale)) / 2.0, y_max - (bbox_h - (h * scale)) / 2.0
    SCALE = 100.0
    pc_master = pyclipper.Pyclipper()
    sil_rects = [
        [
            (int((top_x + st * scale) * SCALE), int((top_y - (py + 1) * scale) * SCALE)),
            (int((top_x + en * scale) * SCALE), int((top_y - (py + 1) * scale) * SCALE)),
            (int((top_x + en * scale) * SCALE), int((top_y - py * scale) * SCALE)),
            (int((top_x + st * scale) * SCALE), int((top_y - py * scale) * SCALE)),
        ]
        for py, st, en in opaque_runs
    ]
    pc_master.AddPaths(sil_rects, pyclipper.PT_SUBJECT, True)
    try:
        sil = pc_master.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)
        if sil:
            smooth_radius = int(scale * 0.5 * SCALE)
            if smooth_radius > 0:
                pco_smooth = pyclipper.PyclipperOffset()
                pco_smooth.AddPaths(sil, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
                sil = pco_smooth.Execute(smooth_radius)
                pco_smooth.Clear()
                pco_smooth.AddPaths(sil, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
                sil = pco_smooth.Execute(-smooth_radius)
    except Exception: sil = []
    if not sil: return {}
    offset_delta = scale * 1.5 * SCALE
    final_color_contours: dict[str, list[list[tuple[float, float]]]] = {}
    pc = pyclipper.Pyclipper()
    pco = pyclipper.PyclipperOffset()
    pc_clip = pyclipper.Pyclipper()
    for hex_col, runs in color_runs.items():
        pc.Clear()
        scaled_rects = [
            [
                (int((top_x + st * scale) * SCALE), int((top_y - (py + 1) * scale) * SCALE)),
                (int((top_x + en * scale) * SCALE), int((top_y - (py + 1) * scale) * SCALE)),
                (int((top_x + en * scale) * SCALE), int((top_y - py * scale) * SCALE)),
                (int((top_x + st * scale) * SCALE), int((top_y - py * scale) * SCALE)),
            ]
            for py, st, en in runs
        ]
        pc.AddPaths(scaled_rects, pyclipper.PT_SUBJECT, True)
        try:
            unioned = pc.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)
            if not unioned: continue
            pco.Clear()
            pco.AddPaths(unioned, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
            dilated = pco.Execute(offset_delta)
            pc_clip.Clear()
            pc_clip.AddPaths(dilated, pyclipper.PT_SUBJECT, True)
            pc_clip.AddPaths(sil, pyclipper.PT_CLIP, True)
            final_clipped = pc_clip.Execute(pyclipper.CT_INTERSECTION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)
            result = [[(pt[0] / SCALE, pt[1] / SCALE) for pt in p] for p in final_clipped]
            if result: final_color_contours[hex_col] = result
        except Exception: pass
    _NATIVE_CONTOUR_CACHE[contour_cache_key] = final_color_contours
    return final_color_contours
def get_icon_info(colors: typing.Union[list, dict], angle: int, icon_name: str, old_icons: dict={}, is_font: bool=False):
    if not angle: angle = 0
    angle = angle % 360
    if isinstance(colors, list):
        return {
            "colors": colors,
            "image": None,
            "type": "gradient",
            "angle": angle,
            "gradient_type": "linear",
            "mask_type": "none"
        }
    if isinstance(colors, dict):
        specified = colors.get(icon_name)
        if old_icons.get(icon_name) and not specified: specified = {"colors": _resolve_icon_colors(icon_name, colors), "image": old_icons.get(icon_name), "type": "gradient+image"}
        if is_font and not specified: specified = colors.get("_font")
        if not specified: specified = colors.get("*")
        if not specified or type(specified) not in (list, dict, str):
            mask_type, icon_image = _resolve_icon_image(icon_name, colors, old_icons)
            return {
                "colors": ["#ffffff"],
                "image": icon_image,
                "type": "static",
                "angle": angle,
                "gradient_type": "linear",
                "mask_type": mask_type
            }
        if isinstance(specified, dict):
            base = {}
            star = colors.get("*")
            if isinstance(star, dict): base.update(star)
            font_cfg = colors.get("_font")
            if isinstance(font_cfg, dict): base.update(font_cfg)
            base.update(specified)
            if base.get("type") not in ("static", "gradient", "image", "gradient+image"): base["type"] = "static"
            if base.get("gradient_type") == "global":
                if colors.get("_gradient_type") is None: colors["_gradient_type"] = "linear"
                base["gradient_type"] = colors.get("_gradient_type")
            if base.get("gradient_type") not in ("linear", "radial", "conic"): base["gradient_type"] = "linear"
            img_val = base.get("image")
            if img_val is None or not isinstance(img_val, str) or not _cached_path_exists(img_val): base["image"] = None
            if base.get("colors") is None or not isinstance(base.get("colors"), list):
                base["colors"] = ["#ffffff"]
                if base.get("type") not in ("image", "gradient+image"): base["type"] = "static"
            if base.get("type") is None or not isinstance(base.get("type"), str): base["type"] = "static"
            if base.get("angle") is None or not isinstance(base.get("angle"), (int, float)): base["angle"] = angle
            if base.get("mask_type") is None or base.get("mask_type") not in ("none", "basic", "alpha", "whiteout"): base["mask_type"] = _resolve_mask_type(icon_name, colors, old_icons)
            base["angle"] %= 360
            return base
        elif isinstance(specified, (list, str)):
            icon_colors = _resolve_icon_colors(icon_name, colors)
            mask_type, icon_image = _resolve_icon_image(icon_name, colors, old_icons)
            return {
                "colors": icon_colors,
                "image": icon_image,
                "type": "image" if icon_image else ("gradient" if len(icon_colors) > 1 else "static"),
                "angle": angle,
                "gradient_type": "linear",
                "mask_type": mask_type
            }
    mask_type = _resolve_mask_type(icon_name, colors, old_icons)
    return {
        "colors": ["#ffffff"],
        "image": None,
        "type": "static",
        "angle": angle,
        "gradient_type": "linear",
        "mask_type": mask_type
    }
def get_midpoint_color(hex_colors):
    if not hex_colors: return "#000000"
    if len(hex_colors) == 1: return hex_colors[0]
    rgb_start = _hex_to_rgb_tuple(hex_colors[0])
    rgb_end = _hex_to_rgb_tuple(hex_colors[-1])
    return f"#{(rgb_start[0] + rgb_end[0]) // 2:02x}{(rgb_start[1] + rgb_end[1]) // 2:02x}{(rgb_start[2] + rgb_end[2]) // 2:02x}"
def hex_to_rgb(hex_color: str): return np.array(_hex_to_rgb_tuple(hex_color))
def clear_cache() -> None:
    IMAGE_CACHE.clear()
    _BASE_GRADIENT_CACHE.clear()
    _GRADIENT_RGB_CACHE.clear()
    _LOGO_ARRAY_CACHE.clear()
def locate_all_assets(start: Path) -> tuple[list[Path], list[Path], list[Path]]:
    imagesets = []
    imagesetdata_files = []
    builderfonts = []
    for dirpath, _, filenames in os.walk(start):
        fname_set = set(filenames)
        if IMAGESET_IMG_NAME in fname_set: imagesets.append(Path(dirpath).relative_to(start))
        for fname in filenames:
            if fname == IMAGESET_LUA_NAME: imagesetdata_files.append(Path(dirpath, fname).relative_to(start))
            elif fname in (BUILDERFONT_ICON_NAME, BUILDERFONT_FILLED_ICON_NAME): builderfonts.append(Path(dirpath, fname).relative_to(start))
    if not imagesets: raise ImageSetDataNotFoundError("Failed to find path to ImageSetData")
    if not imagesetdata_files: raise ImageSetsNotFoundError("Failed to find path to ImageSets")
    if not builderfonts: raise ImageSetsNotFoundError("Failed to find path to BuilderFonts")
    return imagesets, imagesetdata_files, builderfonts
def parse_lua_content(content: str) -> dict[str, dict[str, dict[str, str | int]]]:
    icon_map: dict[str, dict[str, dict[str, str | int]]] = {}
    for size_match in _IMAGE_SIZE_RE.finditer(content):
        size, data = size_match.group(1), size_match.group(2)
        size_dict = icon_map.setdefault(size, {})
        for icon_match in _ICON_DATA_RE.finditer(data):
            name, x, y, w, h, image_set = icon_match.groups()
            size_dict[name] = {
                "image_set": image_set,
                "x": int(x),
                "y": int(y),
                "w": int(w),
                "h": int(h)
            }
    return icon_map
def get_icon_map(filepath: Path) -> dict[str, dict[str, dict[str, str | int]]]:
    with open(filepath, "r", encoding="utf-8") as file: return parse_lua_content(file.read())
def _get_base_gradient(width: int, height: int, angle: int, gradient_type: str) -> tuple[np.ndarray, float, float]:
    key = (width, height, angle, gradient_type)
    cached = _BASE_GRADIENT_CACHE.get(key)
    if cached is not None: return cached
    angle_adj = angle - 90
    x = np.linspace(0, 1, width)
    y = np.linspace(0, 1, height)
    xx, yy = np.meshgrid(x, y)
    if gradient_type == "radial": gradient = np.sqrt((xx - 0.5) ** 2 + (yy - 0.5) ** 2)
    elif gradient_type == "conic": gradient = np.arctan2(yy - 0.5, xx - 0.5)
    else:
        angle_rad = np.radians(angle_adj)
        gradient = xx * np.cos(angle_rad) + yy * np.sin(angle_rad)
    res = (gradient, float(gradient.min()), float(gradient.max()))
    _BASE_GRADIENT_CACHE[key] = res
    return res
def _create_gradient_rgb_array(
    size: tuple[int, int],
    colors: list[str],
    angle: int,
    alpha_arr: np.ndarray | None = None,
    gradient_type: str="linear"
) -> np.ndarray:
    width, height = size
    rgb_colors = [_hex_to_rgb_tuple(c) for c in colors]
    if len(rgb_colors) <= 1:
        result = np.empty((height, width, 3), dtype=np.uint8)
        result[:] = rgb_colors[0] if rgb_colors else (255, 255, 255)
        return result
    gradient, gmin, gmax = _get_base_gradient(width, height, angle, gradient_type)
    if alpha_arr is not None:
        valid_pixels = gradient[alpha_arr > 0]
        if valid_pixels.size > 0:
            gmin = float(valid_pixels.min())
            gmax = float(valid_pixels.max())
    rgb_cache_key = (width, height, tuple(colors), angle, gradient_type, gmin, gmax)
    cached_rgb = _GRADIENT_RGB_CACHE.get(rgb_cache_key)
    if cached_rgb is not None: return cached_rgb
    denom = gmax - gmin
    if denom == 0.0: norm = np.zeros_like(gradient)
    else: norm = np.clip((gradient - gmin) / denom, 0.0, 1.0)
    xp = np.linspace(0.0, 1.0, len(rgb_colors))
    result = np.empty((height, width, 3), dtype=np.uint8)
    color_array = np.array(rgb_colors, dtype=float).T
    norm_flat = norm.ravel()
    for channel in range(3):
        flat = np.interp(norm_flat, xp, color_array[channel])
        np.round(flat, out=flat)
        result[..., channel] = flat.reshape((height, width)).astype(np.uint8)
    if len(_GRADIENT_RGB_CACHE) < 4096: _GRADIENT_RGB_CACHE[rgb_cache_key] = result
    return result
def create_gradient_image(size: tuple[int, int], colors: list[str], angle: int, icon_image: Image.Image=None, gradient_type: str="linear") -> Image.Image:
    alpha_arr = None
    if icon_image is not None:
        icon_arr = np.asarray(icon_image)
        if icon_arr.ndim == 3 and icon_arr.shape[-1] == 4: alpha_arr = icon_arr[..., 3]
    rgb_arr = _create_gradient_rgb_array(size, colors, angle, alpha_arr, gradient_type)
    return Image.fromarray(rgb_arr)
def get_mask(colors: typing.Union[list[str], dict[str, typing.Any]], angle: int, size: tuple[int, int], icon_name: str="*", icon_image: Image.Image=None, old_icons: dict[str, str]={}) -> Image.Image:
    info = get_icon_info(colors, angle, icon_name, old_icons)
    icon_type = info.get("type", "gradient")
    gradient_type = info.get("gradient_type", "linear")
    color_str = "-".join(info["colors"])
    key = f"{color_str}-{icon_type}-{angle}-{size[0]}-{size[1]}-{icon_name}-{gradient_type}"
    if key in IMAGE_CACHE: return IMAGE_CACHE[key].copy()
    if icon_type == "static": mask = Image.new("RGBA", size, get_midpoint_color(info["colors"]))
    elif icon_type in ("gradient", "gradient+image"): mask = create_gradient_image(size, info["colors"], info["angle"], icon_image, gradient_type)
    else: mask = Image.new("RGBA", size, "#ffffff")
    IMAGE_CACHE[key] = mask
    return mask.copy()
def _get_centered_logo_array(logo_path: str, size: tuple[int, int]) -> np.ndarray:
    cache_key = (logo_path, size)
    cached = _LOGO_ARRAY_CACHE.get(cache_key)
    if cached is not None: return cached
    with Image.open(logo_path) as logo_img: custom_logo = logo_img.convert("RGBA")
    custom_logo.thumbnail(size, resample=Image.Resampling.LANCZOS)
    centered_logo = Image.new("RGBA", size, (0, 0, 0, 0))
    x = (size[0] - custom_logo.width) // 2
    y = (size[1] - custom_logo.height) // 2
    centered_logo.paste(custom_logo, (x, y), mask=custom_logo)
    arr = np.array(centered_logo)
    _LOGO_ARRAY_CACHE[cache_key] = arr
    return arr
def _apply_icon_modification_inplace(
    icon_view: np.ndarray,
    info: dict,
    force_whiteout: bool=False
) -> None:
    h, w = icon_view.shape[:2]
    size = (w, h)
    icon_type = info.get("type", "gradient")
    if icon_type in ("image", "gradient+image") and info.get("image"):
        icon_view[:] = _get_centered_logo_array(str(info["image"]), size)
        return
    mask_type = "whiteout" if force_whiteout else info.get("mask_type", "none")
    if icon_type == "static":
        rgb_val = _hex_to_rgb_tuple(get_midpoint_color(info["colors"]))
        if mask_type == "alpha":
            icon_view[..., :3] = rgb_val
            icon_view[..., 3] = 255
        elif mask_type == "whiteout":
            cond = (icon_view[..., 3] > 0) & (icon_view[..., 0] > 175) & (icon_view[..., 1] > 175) & (icon_view[..., 2] > 175)
            icon_view[cond, :3] = rgb_val
        else: icon_view[..., :3] = rgb_val
        return
    if icon_type in ("gradient", "gradient+image"):
        mask_rgb = _create_gradient_rgb_array(
            size,
            info["colors"],
            info["angle"],
            icon_view[..., 3],
            info.get("gradient_type", "linear")
        )
    else: mask_rgb = np.full((h, w, 3), 255, dtype=np.uint8)
    if mask_type == "alpha":
        icon_view[..., :3] = mask_rgb
        icon_view[..., 3] = 255
    elif mask_type == "whiteout":
        cond = (icon_view[..., 3] > 0) & (icon_view[..., 0] > 175) & (icon_view[..., 1] > 175) & (icon_view[..., 2] > 175)
        icon_view[cond, :3] = mask_rgb[cond]
    else: icon_view[..., :3] = mask_rgb
def interpolate_gradient(hex_stops: list[str], t: float) -> tuple[float, float, float, float]:
    t = max(0.0, min(1.0, t))
    if len(hex_stops) == 1:
        r, g, b = _hex_to_rgb_tuple(hex_stops[0])
        return r / 255.0, g / 255.0, b / 255.0, 1.0
    n = len(hex_stops) - 1
    scaled = t * n
    ind = min(int(scaled), n - 1)
    lt = scaled - ind
    c1, c2 = _hex_to_rgb_tuple(hex_stops[ind]), _hex_to_rgb_tuple(hex_stops[ind + 1])
    r = (c1[0] + (c2[0] - c1[0]) * lt) / 255.0
    g = (c1[1] + (c2[1] - c1[1]) * lt) / 255.0
    b = (c1[2] + (c2[2] - c1[2]) * lt) / 255.0
    return min(r, 1.0), min(g, 1.0), min(b, 1.0), 1.0
def process_single_user_file(filepath, base_directory, colors, angle, old_icons):
    source: Path = filepath["source"]
    target: list[str] = filepath["target"]
    if not source.is_file() or source.suffix.lower() not in SUPPORTED_FILETYPES: return
    target_path: Path = Path(base_directory, *target)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source, formats=("PNG",)) as image: arr = np.array(image.convert("RGBA"))
    info = get_icon_info(colors, angle, source.name, old_icons)
    info = dict(info)
    info["mask_type"] = "none"
    if info["type"] in ("image", "gradient+image"): info["image"] = None
    _apply_icon_modification_inplace(arr, info, force_whiteout=False)
    Image.fromarray(arr, mode="RGBA").save(target_path, format="PNG", optimize=False)
def determine_color_limits(
    base_directory: Path,
    builder_fonts: typing.List[Path],
    colors: dict | list,
    angle: int=0
) -> dict:
    try: old_icons = get_old_icons()
    except Exception: old_icons = {}
    estimated_colors = 0
    unique_gradients = set()
    unique_statics = set()
    image_unique_cache: dict[str, int] = {}
    for font_path in builder_fonts:
        with TTFont(Path(base_directory, font_path), lazy=True) as font: glyph_order = font.getGlyphOrder()
        for icon_name in glyph_order:
            if icon_name in DEF_BLOCK: continue
            icon_info = get_icon_info(colors, angle, icon_name, old_icons, is_font=True)
            icon_type = icon_info.get("type", "static")
            icon_stops = tuple(icon_info.get("colors", ["#ffffff"]))
            if icon_type == "image" and icon_info.get("image"):
                icon_max_colors = int(max(1, min(4096, icon_info.get("max_colors", 64))))
                image_path = icon_info.get("image")
                actual_colors = icon_max_colors
                if isinstance(image_path, str) and _cached_path_exists(image_path):
                    if image_path not in image_unique_cache:
                        try:
                            with Image.open(image_path, formats=("PNG",)) as img:
                                img = img.convert("RGBA")
                                img.thumbnail((128, 128), resample=Image.Resampling.LANCZOS)
                                arr = np.array(img)
                                valid_pixels = arr[arr[..., 3] >= 80]
                                if len(valid_pixels) > 0:
                                    packed = (
                                        (valid_pixels[:, 0].astype(np.uint32) << 16)
                                        | (valid_pixels[:, 1].astype(np.uint32) << 8)
                                        | valid_pixels[:, 2].astype(np.uint32)
                                    )
                                    image_unique_cache[image_path] = int(np.unique(packed).size)
                                else: image_unique_cache[image_path] = 0
                        except Exception: image_unique_cache[image_path] = icon_max_colors
                    actual_colors = min(image_unique_cache[image_path], icon_max_colors)
                estimated_colors += actual_colors
            elif icon_type == "static": unique_statics.add(icon_stops)
            else: unique_gradients.add(icon_stops)
    estimated_colors += len(unique_statics)
    estimated_colors += len(unique_gradients) * 16
    exceeds = estimated_colors > CPAL_LIMIT
    scale_factor = (CPAL_LIMIT / estimated_colors) if exceeds else 1.0
    return {
        "estimated_colors": estimated_colors,
        "exceeds": exceeds,
        "max_image_colors": max(2, int(64 * scale_factor)),
        "max_gradient_bands": max(4, int(16 * scale_factor))
    }
def generate_user_selected_files(
    base_directory: Path,
    colors: list[str],
    angle: int,
    user_selected_files: list[dict[str, Path | list[str]]]
) -> None:
    try: old_icons = get_old_icons()
    except Exception: old_icons = {}
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = [
            executor.submit(process_single_user_file, filepath, base_directory, colors, angle, old_icons)
            for filepath in user_selected_files
        ]
        concurrent.futures.wait(futures)
def generate_additional_files(base_directory: Path, additional_files: Path, colors: list[str], angle: int, studio: bool) -> None:
    index_filepath: Path = additional_files / "__index__.json"
    if not index_filepath.is_file(): return
    with open(index_filepath, "r", encoding="utf-8") as file: data: dict = json.load(file)
    try: old_icons = get_old_icons()
    except Exception: old_icons = {}
    tasks: list[tuple[Path, Path]] = []
    for filepath in additional_files.iterdir():
        fname = filepath.name
        if fname == index_filepath.name or fname == ".DS_Store": continue
        if not studio and "studio-" in fname: continue
        if fname == "buildericon.json":
            with open(filepath, "r", encoding="utf-8") as file: builder_icons_data: dict = json.load(file)
            dest_json = Path(base_directory, "ExtraContent", "LuaPackages", "Packages", "_Index", "BuilderIcons", "BuilderIcons", "BuilderIcons.json")
            with open(dest_json, "w", encoding="utf-8") as file: json.dump(builder_icons_data, file, indent=4)
            continue
        if isinstance(colors, dict):
            authorized = False
            if colors.get(fname): authorized = True
            if colors.get("_all_optional") is True: authorized = True
            elif "voicechat-" in fname and colors.get("_voice_chat") is True: authorized = True
            elif "cursor-" in fname and colors.get("_cursor") is True: authorized = True
            elif "leaderboard-" in fname and colors.get("_leaderboard") is True: authorized = True
            elif "emotes-" in fname and colors.get("_emotes") is True: authorized = True
            elif "devconsole-" in fname and colors.get("_devconsole") is True: authorized = True
            elif "menubar-" in fname and colors.get("_menubar") is True: authorized = True
            elif "topbar-" in fname and colors.get("_topbar") is True: authorized = True
            elif "other-" not in fname: authorized = True
            if "voicechat-" in fname and colors.get("_voice_chat") is False: authorized = False
            elif "cursor-" in fname and colors.get("_cursor") is False: authorized = False
            elif "leaderboard-" in fname and colors.get("_leaderboard") is False: authorized = False
            elif "emotes-" in fname and colors.get("_emotes") is False: authorized = False
            elif "devconsole-" in fname and colors.get("_devconsole") is False: authorized = False
            elif "menubar-" in fname and colors.get("_menubar") is False: authorized = False
            elif "topbar-" in fname and colors.get("_topbar") is False: authorized = False
            if not authorized: continue
        target = data.get(fname)
        if not target or not isinstance(target, list): continue
        target_path = Path(base_directory, *target)
        tasks.append((filepath, target_path))
    def _process_additional(item: tuple[Path, Path]) -> None:
        src, dst = item
        dst.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(src, formats=("PNG",)) as image: arr = np.array(image.convert("RGBA"))
        info = get_icon_info(colors, angle, src.name, old_icons)
        if info["type"] == "gradient+image":
            info = dict(info)
            info["image"] = None
        _apply_icon_modification_inplace(arr, info, force_whiteout=False)
        Image.fromarray(arr, mode="RGBA").save(dst, format="PNG", optimize=False)
    if tasks:
        with concurrent.futures.ThreadPoolExecutor() as executor: list(executor.map(_process_additional, tasks))
def generate_imagesets(
    base_directory: Path,
    icon_map: dict[str, dict[str, dict[str, str | int]]],
    colors: list[str],
    angle: int
) -> None:
    clear_cache()
    blacklist: set[str] = set(get_blacklist(get_authorized_from_blacklist(colors)))
    formatted_icon_map: dict[str, dict[str, typing.Any]] = {}
    try: old_icons = get_old_icons()
    except Exception: old_icons = {}
    for _, icons in icon_map.items():
        for icon_name, data in icons.items():
            if icon_name in blacklist: continue
            image_set: str = data["image_set"]
            x: int = data["x"]
            y: int = data["y"]
            w: int = data["w"]
            h: int = data["h"]
            entry = formatted_icon_map.get(image_set)
            if entry is None:
                img_path = (base_directory / image_set).with_suffix(".png")
                entry = {"path": img_path, "icons": []}
                formatted_icon_map[image_set] = entry
            entry["icons"].append({"name": icon_name, "box": (x, y, x + w, y + h)})
    def _process_imageset(image_set_data: dict[str, typing.Any]) -> Path | None:
        path: Path = image_set_data["path"]
        if not path.is_file(): return None
        with Image.open(path, formats=("PNG",)) as image: sheet_arr = np.array(image.convert("RGBA"))
        for icon_data in image_set_data["icons"]:
            icon_name = icon_data["name"]
            x0, y0, x1, y1 = icon_data["box"]
            if x0 < 0 or y0 < 0 or x1 > sheet_arr.shape[1] or y1 > sheet_arr.shape[0] or y1 <= y0 or x1 <= x0: continue
            icon_view = sheet_arr[y0:y1, x0:x1]
            if icon_view.shape[0] == 0 or icon_view.shape[1] == 0: continue
            icon_info = get_icon_info(colors, angle, icon_name, old_icons)
            force_whiteout = icon_name.startswith("icons/controls/voice/")
            _apply_icon_modification_inplace(icon_view, icon_info, force_whiteout=force_whiteout)
        Image.fromarray(sheet_arr, mode="RGBA").save(path, format="PNG", optimize=False)
        return path.resolve()
    valid_entries = [e for e in formatted_icon_map.values() if e["path"].is_file()]
    if valid_entries:
        with concurrent.futures.ThreadPoolExecutor() as executor: actually_modified = set(filter(None, executor.map(_process_imageset, valid_entries)))
        for file_path in list(base_directory.rglob("*.png")):
            if file_path.resolve() not in actually_modified:
                try: file_path.unlink()
                except OSError: pass
        for dirpath, _, _ in os.walk(base_directory, topdown=False):
            dp = Path(dirpath)
            if dp != base_directory and not any(dp.iterdir()):
                try: dp.rmdir()
                except OSError: pass
def generate_colored_fonts(
    base_directory: Path,
    builder_fonts: typing.List[Path],
    colors: dict | list,
    angle: int=0,
    limits: dict=None,
    submit_status: typing.Callable[[str, float], None]=None,
    percent_offset: float=0.0,
    percent_max: float=100.0
) -> None:
    if limits is None: limits = {"max_image_colors": 64, "max_gradient_bands": 16}
    GLOBAL_MAX_IMAGE_COLORS = limits["max_image_colors"]
    GLOBAL_MAX_BANDS = limits["max_gradient_bands"]
    angle = angle % 360
    try: old_icons = get_old_icons()
    except Exception: old_icons = {}
    fonts_data = []
    total_icons = 0
    for font_path in builder_fonts:
        font = TTFont(Path(base_directory, font_path))
        original_order = list(font.getGlyphOrder())
        total_icons += len(original_order)
        fonts_data.append((font_path, font, original_order))
    cur_passed = 0
    SCALE = 100.0
    for font_path, font, original_order in fonts_data:
        SUB_GLYPH_CACHE.clear()
        units = font["head"].unitsPerEm
        glyf_table = font["glyf"]
        hmtx_metrics = font["hmtx"].metrics
        glyph_set = font.getGlyphSet()
        poly_pen = _PolygonPen(glyph_set)
        tt_pen = TTGlyphPen(None)
        clipper = pyclipper.Pyclipper()
        extra_names = []
        extra_names_set = set()
        color_glyphs = {}
        master_palette: list[tuple[float, float, float, float]] = []
        palette_cache: dict[typing.Any, int] = {}
        def get_palette_start_ind(stops: list[str], n_bands: int) -> int:
            key = (tuple(stops), n_bands)
            if key not in palette_cache:
                palette_cache[key] = len(master_palette)
                master_palette.extend(interpolate_gradient(stops, i / (n_bands - 1)) for i in range(n_bands))
            return palette_cache[key]
        def get_solid_color_ind(hex_col: str) -> int:
            cache_key = f"solid_{hex_col}"
            if cache_key not in palette_cache:
                r, g, b = _hex_to_rgb_tuple(hex_col)
                palette_cache[cache_key] = len(master_palette)
                master_palette.append((r / 255.0, g / 255.0, b / 255.0, 1.0))
            return palette_cache[cache_key]
        for icon_name in original_order:
            if submit_status:
                current_percent = (cur_passed / max(1, total_icons)) * 100
                calc_percent = percent_offset + (current_percent / 100 * (percent_max - percent_offset))
                submit_status.submit(f"[MOD_GEN] Generating Font Files.. [{cur_passed}/{total_icons}]", calc_percent)
            cur_passed += 1
            if icon_name in DEF_BLOCK: continue
            icon_info = get_icon_info(colors, angle, icon_name, old_icons, is_font=True)
            icon_img = icon_info.get("image", None)
            icon_stops = icon_info.get("colors", ["#ffffff"])
            icon_angle = icon_info.get("angle", 0)
            icon_type = icon_info.get("type", "static")
            if icon_type == "image" and icon_img:
                icon_max_colors = int(max(1, min(GLOBAL_MAX_IMAGE_COLORS, icon_info.get("max_colors", GLOBAL_MAX_IMAGE_COLORS))))
                native_dict = _get_native_color_contours(icon_img, units, icon_name, glyf_table, max_colors=icon_max_colors)
                if not native_dict: continue
                orig_aw = hmtx_metrics[icon_name][0]
                layers = []
                band_ind = 0
                for hex_col, color_contours in native_dict.items():
                    color_ind = get_solid_color_ind(hex_col)
                    if sub := _write_sub_glyph(icon_name, f"n{band_ind}", color_contours, font, glyf_table, orig_aw, pen=tt_pen, direct_glyf_insert=True): layers.append((sub, color_ind))
                    band_ind += 1
                if not layers: continue
                for s, _ in layers:
                    if s not in extra_names_set:
                        extra_names.append(s)
                        extra_names_set.add(s)
                color_glyphs[icon_name] = layers
                continue
            if icon_type == "static":
                if len(icon_stops) > 1: color_ind = get_solid_color_ind(get_midpoint_color(icon_stops))
                else: color_ind = get_solid_color_ind(icon_stops[0])
                contours = _get_outline_contours(icon_name, font, glyph_set=glyph_set, poly_pen=poly_pen)
                if not contours: continue
                orig_aw = hmtx_metrics[icon_name][0]
                if sub := _write_sub_glyph(icon_name, "static_layer", contours, font, glyf_table, orig_aw, pen=tt_pen, direct_glyf_insert=True):
                    if sub not in extra_names_set:
                        extra_names.append(sub)
                        extra_names_set.add(sub)
                    color_glyphs[icon_name] = [(sub, color_ind)]
                continue
            if icon_type in ("gradient", "gradient+image"):
                icon_gradient_type = icon_info.get("gradient_type", "linear")
                image_and_grad = bool(icon_img and icon_type == "gradient+image")
                contours = (
                    _get_image_contours(icon_img, units, icon_name, glyf_table)
                    if image_and_grad
                    else _get_outline_contours(icon_name, font, glyph_set=glyph_set, poly_pen=poly_pen)
                )
                if not contours: continue
                xs = [pt[0] for p in contours for pt in p]
                ys = [pt[1] for p in contours for pt in p]
                if not xs or not ys: continue
                if image_and_grad:
                    og = glyf_table.get(icon_name)
                    if og and hasattr(og, "xMin"):
                        cx = (float(og.xMax) + float(og.xMin)) * 0.5
                        cy = (float(og.yMax) + float(og.yMin)) * 0.5
                    else: cx, cy = float(units) * 0.5, float(units) * 0.5
                else: cx, cy = (min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5
                slice_angle = icon_angle % 360
                if slice_angle == 0:
                    r_xs, r_ys = xs, ys
                    cos_inv, sin_inv = 1.0, 0.0
                else:
                    rad = math.radians(slice_angle)
                    cos_a, sin_a = math.cos(rad), math.sin(rad)
                    r_xs = [cos_a * (x - cx) - sin_a * (y - cy) + cx for x, y in zip(xs, ys)]
                    r_ys = [sin_a * (x - cx) + cos_a * (y - cy) + cy for x, y in zip(xs, ys)]
                    cos_inv, sin_inv = cos_a, -sin_a
                r_y_min, r_y_max = min(r_ys), max(r_ys)
                r_x_min, r_x_max = min(r_xs), max(r_xs)
                orig_aw = hmtx_metrics[icon_name][0]
                layers = []
                grad_cx = (r_x_min + r_x_max) * 0.5
                grad_cy = (r_y_min + r_y_max) * 0.5
                max_radius = max(math.hypot(x - grad_cx, y - grad_cy) for x, y in zip(r_xs, r_ys))
                glyph_height = r_y_max - r_y_min
                if glyph_height > 0: n_bands = min(GLOBAL_MAX_BANDS, max(4, int(glyph_height / 60.0)))
                else: n_bands = min(GLOBAL_MAX_BANDS, 8)
                start_ind = get_palette_start_ind(icon_stops, n_bands)
                scaled_contours = []
                for poly in contours:
                    if len(poly) < 3: continue
                    cleaned = pyclipper.CleanPolygon([(int(x * SCALE), int(y * SCALE)) for x, y in poly])
                    if len(cleaned) >= 3: scaled_contours.append(cleaned)
                if not scaled_contours: continue
                for band in range(n_bands):
                    clip_paths = []
                    if icon_gradient_type == "radial":
                        r_inner = (band / n_bands) * max_radius
                        r_outer = ((band + 1) / n_bands) * max_radius + 20.0
                        outer_ring = [(grad_cx + r_outer * ux, grad_cy + r_outer * uy) for ux, uy in _RADIAL_UNIT_OUTER]
                        inner_ring = [(grad_cx + r_inner * ux, grad_cy + r_inner * uy) for ux, uy in _RADIAL_UNIT_INNER]
                        clip_paths = [outer_ring, inner_ring]
                    elif icon_gradient_type == "conic":
                        angle_start = (band / n_bands) * 360
                        angle_end = ((band + 1) / n_bands) * 360 + 3.0
                        wedge_radius = max_radius * 1.5
                        wedge = [(grad_cx, grad_cy)]
                        wedge.extend([
                            (grad_cx + wedge_radius * _CONIC_UNIT[a][0], grad_cy + wedge_radius * _CONIC_UNIT[a][1])
                            for a in range(int(angle_start), int(angle_end) + 1, 2)
                        ])
                        clip_paths = [wedge]
                    elif icon_gradient_type == "linear":
                        band_size = glyph_height / n_bands
                        lo = r_y_min + band * band_size
                        hi = r_y_min + (band + 1) * band_size
                        if band < n_bands - 1: hi += 50.0
                        safe_x_min, safe_x_max = r_x_min - 1000, r_x_max + 1000
                        clip_paths = [[(safe_x_min, lo), (safe_x_max, lo), (safe_x_max, hi), (safe_x_min, hi)]]
                    if slice_angle == 0:
                        scaled_clip_paths = [
                            [(int(px * SCALE), int(py * SCALE)) for px, py in poly]
                            for poly in clip_paths
                        ]
                    else:
                        scaled_clip_paths = [
                            [
                                (
                                    int((cos_inv * (px - cx) - sin_inv * (py - cy) + cx) * SCALE),
                                    int((sin_inv * (px - cx) + cos_inv * (py - cy) + cy) * SCALE),
                                )
                                for px, py in poly
                            ]
                            for poly in clip_paths
                        ]
                    clipped = _clip_contours_to_shape(scaled_contours, scaled_clip_paths, pc=clipper)
                    if sub := _write_sub_glyph(icon_name, band, clipped, font, glyf_table, orig_aw, pen=tt_pen, direct_glyf_insert=True): layers.append((sub, start_ind + band))
                for s, _ in layers:
                    if s not in extra_names_set:
                        extra_names.append(s)
                        extra_names_set.add(s)
                color_glyphs[icon_name] = layers
        full_order = original_order + extra_names
        font.setGlyphOrder(full_order)
        glyf_table.glyphOrder = full_order
        font["CPAL"] = buildCPAL([master_palette])
        if color_glyphs: font["COLR"] = buildCOLR(color_glyphs)
        save_path = Path(base_directory, font_path).with_name(Path(font_path).stem + "Custom" + Path(font_path).suffix)
        font.save(save_path)
        font.close()
def get_authorized_from_blacklist(colors: list):
    if not isinstance(colors, dict): return []
    total = []
    if colors.get("_voice_chat") == True:
        total += [
            "icons/controls/voice/microphone_0_dark",
            "icons/controls/voice/microphone_0_light",
            "icons/controls/voice/microphone_0_small_dark",
            "icons/controls/voice/microphone_0_small_light",
            "icons/controls/voice/microphone_100_dark",
            "icons/controls/voice/microphone_100_light",
            "icons/controls/voice/microphone_100_small_dark",
            "icons/controls/voice/microphone_100_small_light",
            "icons/controls/voice/microphone_20_dark",
            "icons/controls/voice/microphone_20_light",
            "icons/controls/voice/microphone_20_small_dark",
            "icons/controls/voice/microphone_20_small_light",
            "icons/controls/voice/microphone_40_dark",
            "icons/controls/voice/microphone_40_light",
            "icons/controls/voice/microphone_40_small_dark",
            "icons/controls/voice/microphone_40_small_light",
            "icons/controls/voice/microphone_60_dark",
            "icons/controls/voice/microphone_60_light",
            "icons/controls/voice/microphone_60_small_dark",
            "icons/controls/voice/microphone_60_small_light",
            "icons/controls/voice/microphone_80_dark",
            "icons/controls/voice/microphone_80_light",
            "icons/controls/voice/microphone_80_small_dark",
            "icons/controls/voice/microphone_80_small_light",
            "icons/controls/voice/microphone_error_dark",
            "icons/controls/voice/microphone_error_light",
            "icons/controls/voice/microphone_error_small_dark",
            "icons/controls/voice/microphone_error_small_light",
            "icons/controls/voice/microphone_off_dark",
            "icons/controls/voice/microphone_off_light",
            "icons/controls/voice/microphone_off_small_dark",
            "icons/controls/voice/microphone_off_small_light",
            "icons/controls/voice/microphone_on_dark",
            "icons/controls/voice/microphone_on_light",
            "icons/controls/voice/microphone_on_small_dark",
            "icons/controls/voice/microphone_on_small_light",
            "icons/controls/voice/red_speaker_0_dark",
            "icons/controls/voice/red_speaker_0_light",
            "icons/controls/voice/red_speaker_0_small_dark",
            "icons/controls/voice/red_speaker_0_small_light",
            "icons/controls/voice/red_speaker_100_dark",
            "icons/controls/voice/red_speaker_100_light",
            "icons/controls/voice/red_speaker_100_small_dark",
            "icons/controls/voice/red_speaker_100_small_light",
            "icons/controls/voice/red_speaker_20_dark",
            "icons/controls/voice/red_speaker_20_light",
            "icons/controls/voice/red_speaker_20_small_dark",
            "icons/controls/voice/red_speaker_20_small_light",
            "icons/controls/voice/red_speaker_40_dark",
            "icons/controls/voice/red_speaker_40_light",
            "icons/controls/voice/red_speaker_40_small_dark",
            "icons/controls/voice/red_speaker_40_small_light",
            "icons/controls/voice/red_speaker_60_dark",
            "icons/controls/voice/red_speaker_60_light",
            "icons/controls/voice/red_speaker_60_small_dark",
            "icons/controls/voice/red_speaker_60_small_light",
            "icons/controls/voice/red_speaker_80_dark",
            "icons/controls/voice/red_speaker_80_light",
            "icons/controls/voice/red_speaker_80_small_dark",
            "icons/controls/voice/red_speaker_80_small_light",
            "icons/controls/voice/speaker_0_dark",
            "icons/controls/voice/speaker_0_light",
            "icons/controls/voice/speaker_0_small_dark",
            "icons/controls/voice/speaker_0_small_light",
            "icons/controls/voice/speaker_100_dark",
            "icons/controls/voice/speaker_100_light",
            "icons/controls/voice/speaker_100_small_dark",
            "icons/controls/voice/speaker_100_small_light",
            "icons/controls/voice/speaker_20_dark",
            "icons/controls/voice/speaker_20_light",
            "icons/controls/voice/speaker_20_small_dark",
            "icons/controls/voice/speaker_20_small_light",
            "icons/controls/voice/speaker_40_dark",
            "icons/controls/voice/speaker_40_light",
            "icons/controls/voice/speaker_40_small_dark",
            "icons/controls/voice/speaker_40_small_light",
            "icons/controls/voice/speaker_60_dark",
            "icons/controls/voice/speaker_60_light",
            "icons/controls/voice/speaker_60_small_dark",
            "icons/controls/voice/speaker_60_small_light",
            "icons/controls/voice/speaker_80_dark",
            "icons/controls/voice/speaker_80_light",
            "icons/controls/voice/speaker_80_small_dark",
            "icons/controls/voice/speaker_80_small_light",
            "icons/controls/voice/speaker_error_dark",
            "icons/controls/voice/speaker_error_light",
            "icons/controls/voice/speaker_error_small_dark",
            "icons/controls/voice/speaker_error_small_light",
            "icons/controls/voice/speaker_off_dark",
            "icons/controls/voice/speaker_off_light",
            "icons/controls/voice/speaker_off_small_dark",
            "icons/controls/voice/speaker_off_small_light",
            "icons/controls/voice/speaker_on_dark",
            "icons/controls/voice/speaker_on_light",
            "icons/controls/voice/speaker_on_small_dark",
            "icons/controls/voice/speaker_on_small_light",
            "icons/controls/voice/video_error_dark",
            "icons/controls/voice/video_error_light",
            "icons/controls/voice/video_error_small_dark",
            "icons/controls/voice/video_error_small_light",
            "icons/controls/voice/video_off_dark",
            "icons/controls/voice/video_off_light",
            "icons/controls/voice/video_off_small_dark",
            "icons/controls/voice/video_off_small_light",
            "icons/controls/voice/video_on_dark",
            "icons/controls/voice/video_on_light",
            "icons/controls/voice/video_on_small_dark",
            "icons/controls/voice/video_on_small_light",
            "icons/graphic/camera_on_off",
            "icons/graphic/voicechat_large"
        ]
    if colors.get("_loading") == True:
        total += [
            "icons/graphic/loadingspinner"
        ]
    return total
def get_blacklist(authorized: list=[]) -> list[str]:
    blacklist = [
        "chat_bubble/chat-bubble",
        "chat_bubble/chat-bubble-bottom",
        "chat_bubble/chat-bubble-middle",
        "chat_bubble/chat-bubble-self",
        "chat_bubble/chat-bubble-self-bottom",
        "chat_bubble/chat-bubble-self-middle",
        "chat_bubble/chat-bubble-self-tip",
        "chat_bubble/chat-bubble-self-top",
        "chat_bubble/chat-bubble-self2",
        "chat_bubble/chat-bubble-single",
        "chat_bubble/chat-bubble-tip",
        "chat_bubble/chat-bubble-top",
        "chat_bubble/chat-bubble2",
        "component_assets/avatarBG_dark",
        "component_assets/avatarBG_light",
        "component_assets/bulletDown_17_stroke_3",
        "component_assets/bulletLeft_17",
        "component_assets/bulletLeft_17_stroke_3",
        "component_assets/bulletRight_17",
        "component_assets/bulletRight_17_stroke_3",
        "component_assets/bulletUp_17_stroke_3",
        "component_assets/bullet_17",
        "component_assets/circle_15_stroke_3",
        "component_assets/circle_16",
        "component_assets/circle_17",
        "component_assets/circle_17_mask",
        "component_assets/circle_17_stroke_1",
        "component_assets/circle_17_stroke_3",
        "component_assets/circle_21",
        "component_assets/circle_21_stroke_1",
        "component_assets/circle_22_stroke_3",
        "component_assets/circle_24_stroke_1",
        "component_assets/circle_25",
        "component_assets/circle_26_stroke_3",
        "component_assets/circle_28_padding_10",
        "component_assets/circle_29",
        "component_assets/circle_29_mask",
        "component_assets/circle_29_stroke_1",
        "component_assets/circle_30_stroke_3",
        "component_assets/circle_36",
        "component_assets/circle_36_stroke_1",
        "component_assets/circle_42_stroke_3",
        "component_assets/circle_49",
        "component_assets/circle_49_mask",
        "component_assets/circle_49_stroke_1",
        "component_assets/circle_52_stroke_3",
        "component_assets/circle_60_stroke_2",
        "component_assets/circle_68_stroke_2",
        "component_assets/circle_69_stroke_3",
        "component_assets/circle_72_stroke_3",
        "component_assets/circle_9",
        "component_assets/circle_9_stroke_1",
        "component_assets/contactFullAvatar_large",
        "component_assets/contactFullAvatar_small",
        "component_assets/contactHeadshot",
        "component_assets/dropshadow_16_20",
        "component_assets/dropshadow_17_16",
        "component_assets/dropshadow_17_4",
        "component_assets/dropshadow_17_8",
        "component_assets/dropshadow_24_6",
        "component_assets/dropshadow_25",
        "component_assets/dropshadow_28",
        "component_assets/dropshadow_56_8",
        "component_assets/dropshadow_chatOff",
        "component_assets/dropshadow_chatOn",
        "component_assets/dropshadow_more",
        "component_assets/dropshadow_square_4",
        "component_assets/dropshadow_thumbnail_28",
        "component_assets/genreBG",
        "component_assets/halfcircleLeft_17",
        "component_assets/halfcircleRight_17",
        "component_assets/itemBG_dark",
        "component_assets/itemBG_light",
        "component_assets/profileHeaderBG",
        "component_assets/square_7_stroke_3",
        "component_assets/triangleDown_16",
        "component_assets/triangleLeft_16",
        "component_assets/triangleRight_16",
        "component_assets/triangleUp_16",
        "component_assets/userBG_dark",
        "component_assets/user_60_mask",
        "component_assets/user_glow",
        "component_assets/vignette_246",
        "gradient/gradient_0_100",
        "icons/controls/voice/microphone_0_dark",
        "icons/controls/voice/microphone_0_light",
        "icons/controls/voice/microphone_0_small_dark",
        "icons/controls/voice/microphone_0_small_light",
        "icons/controls/voice/microphone_100_dark",
        "icons/controls/voice/microphone_100_light",
        "icons/controls/voice/microphone_100_small_dark",
        "icons/controls/voice/microphone_100_small_light",
        "icons/controls/voice/microphone_20_dark",
        "icons/controls/voice/microphone_20_light",
        "icons/controls/voice/microphone_20_small_dark",
        "icons/controls/voice/microphone_20_small_light",
        "icons/controls/voice/microphone_40_dark",
        "icons/controls/voice/microphone_40_light",
        "icons/controls/voice/microphone_40_small_dark",
        "icons/controls/voice/microphone_40_small_light",
        "icons/controls/voice/microphone_60_dark",
        "icons/controls/voice/microphone_60_light",
        "icons/controls/voice/microphone_60_small_dark",
        "icons/controls/voice/microphone_60_small_light",
        "icons/controls/voice/microphone_80_dark",
        "icons/controls/voice/microphone_80_light",
        "icons/controls/voice/microphone_80_small_dark",
        "icons/controls/voice/microphone_80_small_light",
        "icons/controls/voice/microphone_error_dark",
        "icons/controls/voice/microphone_error_light",
        "icons/controls/voice/microphone_error_small_dark",
        "icons/controls/voice/microphone_error_small_light",
        "icons/controls/voice/microphone_off_dark",
        "icons/controls/voice/microphone_off_light",
        "icons/controls/voice/microphone_off_small_dark",
        "icons/controls/voice/microphone_off_small_light",
        "icons/controls/voice/microphone_on_dark",
        "icons/controls/voice/microphone_on_light",
        "icons/controls/voice/microphone_on_small_dark",
        "icons/controls/voice/microphone_on_small_light",
        "icons/controls/voice/red_speaker_0_dark",
        "icons/controls/voice/red_speaker_0_light",
        "icons/controls/voice/red_speaker_0_small_dark",
        "icons/controls/voice/red_speaker_0_small_light",
        "icons/controls/voice/red_speaker_100_dark",
        "icons/controls/voice/red_speaker_100_light",
        "icons/controls/voice/red_speaker_100_small_dark",
        "icons/controls/voice/red_speaker_100_small_light",
        "icons/controls/voice/red_speaker_20_dark",
        "icons/controls/voice/red_speaker_20_light",
        "icons/controls/voice/red_speaker_20_small_dark",
        "icons/controls/voice/red_speaker_20_small_light",
        "icons/controls/voice/red_speaker_40_dark",
        "icons/controls/voice/red_speaker_40_light",
        "icons/controls/voice/red_speaker_40_small_dark",
        "icons/controls/voice/red_speaker_40_small_light",
        "icons/controls/voice/red_speaker_60_dark",
        "icons/controls/voice/red_speaker_60_light",
        "icons/controls/voice/red_speaker_60_small_dark",
        "icons/controls/voice/red_speaker_60_small_light",
        "icons/controls/voice/red_speaker_80_dark",
        "icons/controls/voice/red_speaker_80_light",
        "icons/controls/voice/red_speaker_80_small_dark",
        "icons/controls/voice/red_speaker_80_small_light",
        "icons/controls/voice/speaker_0_dark",
        "icons/controls/voice/speaker_0_light",
        "icons/controls/voice/speaker_0_small_dark",
        "icons/controls/voice/speaker_0_small_light",
        "icons/controls/voice/speaker_100_dark",
        "icons/controls/voice/speaker_100_light",
        "icons/controls/voice/speaker_100_small_dark",
        "icons/controls/voice/speaker_100_small_light",
        "icons/controls/voice/speaker_20_dark",
        "icons/controls/voice/speaker_20_light",
        "icons/controls/voice/speaker_20_small_dark",
        "icons/controls/voice/speaker_20_small_light",
        "icons/controls/voice/speaker_40_dark",
        "icons/controls/voice/speaker_40_light",
        "icons/controls/voice/speaker_40_small_dark",
        "icons/controls/voice/speaker_40_small_light",
        "icons/controls/voice/speaker_60_dark",
        "icons/controls/voice/speaker_60_light",
        "icons/controls/voice/speaker_60_small_dark",
        "icons/controls/voice/speaker_60_small_light",
        "icons/controls/voice/speaker_80_dark",
        "icons/controls/voice/speaker_80_light",
        "icons/controls/voice/speaker_80_small_dark",
        "icons/controls/voice/speaker_80_small_light",
        "icons/controls/voice/speaker_error_dark",
        "icons/controls/voice/speaker_error_light",
        "icons/controls/voice/speaker_error_small_dark",
        "icons/controls/voice/speaker_error_small_light",
        "icons/controls/voice/speaker_off_dark",
        "icons/controls/voice/speaker_off_light",
        "icons/controls/voice/speaker_off_small_dark",
        "icons/controls/voice/speaker_off_small_light",
        "icons/controls/voice/speaker_on_dark",
        "icons/controls/voice/speaker_on_light",
        "icons/controls/voice/speaker_on_small_dark",
        "icons/controls/voice/speaker_on_small_light",
        "icons/controls/voice/video_error_dark",
        "icons/controls/voice/video_error_light",
        "icons/controls/voice/video_error_small_dark",
        "icons/controls/voice/video_error_small_light",
        "icons/controls/voice/video_off_dark",
        "icons/controls/voice/video_off_light",
        "icons/controls/voice/video_off_small_dark",
        "icons/controls/voice/video_off_small_light",
        "icons/controls/voice/video_on_dark",
        "icons/controls/voice/video_on_light",
        "icons/controls/voice/video_on_small_dark",
        "icons/controls/voice/video_on_small_light",
        "icons/graphic/camera_on_off",
        "icons/graphic/gamesanditems_2xl",
        "icons/graphic/hearts_large",
        "icons/graphic/loadingspinner",
        "icons/graphic/logomark",
        "icons/graphic/newclothing_3xl",
        "icons/graphic/newclothing_xlarge",
        "icons/graphic/voicechat_large",
        "squircles/fill",
        "squircles/hollow",
        "squircles/hollowBold"
    ]
    if not authorized: return blacklist
    auth_set = set(authorized)
    return [i for i in blacklist if i not in auth_set]
def get_old_icons(blocked: list=[]) -> dict[str, str]:
    global _OLD_ICONS_BASE_CACHE
    if _OLD_ICONS_BASE_CACHE is None:
        old_icons_dir = os.path.join(CUR_PATH, "..", "resources", "old_icons")
        _OLD_ICONS_BASE_CACHE = {
            i.split(".")[0]: os.path.join(old_icons_dir, i)
            for i in os.listdir(old_icons_dir)
        }
    if not blocked: return dict(_OLD_ICONS_BASE_CACHE)
    blocked_set = set(blocked)
    return {k: v for k, v in _OLD_ICONS_BASE_CACHE.items() if k not in blocked_set}
def download_luapackages(version: str, output_directory: str | Path) -> None:
    output_directory = Path(output_directory)
    (output_directory / "download").mkdir(parents=True, exist_ok=True)
    (output_directory / version).mkdir(parents=True, exist_ok=True)
    PROGRESS_BAR.submit("[MOD_GEN] Downloading Packages...", 30)
    packages = [
        ("extracontent-textures.zip", "ExtraContent/textures"),
        ("extracontent-luapackages.zip", "ExtraContent/LuaPackages"),
        ("extracontent-scripts.zip", "ExtraContent/scripts"),
        ("content-textures2.zip", "content/textures"),
        ("content-textures3.zip", "content/textures")
    ]
    def process_package(pkg_name, extract_subpath):
        file_key = f"{version}-{pkg_name}"
        download_url = f"https://setup.rbxcdn.com/channel/common/{file_key}"
        download_path = output_directory / "download" / file_key
        extract_path = output_directory / version / extract_subpath
        REQUESTS.download(download_url, str(download_path), check=True)
        PIP.unzipFile(str(download_path), str(extract_path))
        if os.name != "nt":
            for root_dir, _, files in os.walk(extract_path):
                for file_name in files:
                    if "\\" in file_name:
                        try:
                            corrected_relative_path = file_name.replace("\\", "/").lstrip("/")
                            full_old_path = Path(root_dir) / file_name
                            full_new_path = Path(root_dir) / corrected_relative_path
                            if not full_old_path.exists(): continue
                            for p in reversed(full_new_path.parents):
                                try:
                                    if p.is_file(): p.unlink()
                                except FileNotFoundError: pass
                            full_new_path.parent.mkdir(parents=True, exist_ok=True)
                            if full_old_path.is_file() and full_old_path.stat().st_size == 0 and "." not in full_old_path.name:
                                full_old_path.unlink()
                                continue
                            if full_new_path.is_dir():
                                full_old_path.unlink()
                                continue
                            shutil.move(str(full_old_path), str(full_new_path))
                        except FileNotFoundError: pass
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = [
            executor.submit(process_package, pkg, dest)
            for pkg, dest in packages
        ]
        concurrent.futures.wait(futures)
        for future in futures: future.result()
    PROGRESS_BAR.submit("[MOD_GEN] Finished Downloading Packages..", 45)
def run_generator(versions: str, name: str, colors: list[str], angle: int, studio: bool=False, user_selected_files: list[dict[str, Path | list[str]]] | None = None) -> None:
    try:
        PROGRESS_BAR.start()
        PROGRESS_BAR.submit("[MOD_GEN] Fetching Studio Version!", 0)
        channel = versions["channel"]
        PROGRESS_BAR.submit("[MOD_GEN] Making Base Directories..", 5)
        res_folder = os.path.join(CUR_PATH, "result")
        if os.path.exists(res_folder): shutil.rmtree(res_folder, ignore_errors=True)
        os.makedirs(res_folder)
        os.chmod(res_folder, 0o755)
        studio_version = versions["version"]
        PROGRESS_BAR.submit("[MOD_GEN] Creating Temporary Directories..", 10)
        res_path = os.path.join(CUR_PATH, "result", name)
        with tempfile.TemporaryDirectory(prefix="KlikoModGenerator") as tmpdir:
            temporary_directory: Path = Path(tmpdir)
            temp_target: Path = temporary_directory / name
            temp_target.mkdir(parents=True, exist_ok=True)
            PROGRESS_BAR.submit("[MOD_GEN] Generating Mod Folder..", 15)
            data: dict = {"clientVersionUpload": studio_version, "channel": channel, "watermark": "Generated with Kliko's Mod Tool (OrangeBlox Mod Script)!"}
            with open(temp_target / "info.json", "w", encoding="utf-8") as file: json.dump(data, file, indent=4)
            PROGRESS_BAR.submit("[MOD_GEN] Downloading Roblox Studio Packages..", 20)
            download_luapackages(studio_version, temporary_directory)
            PROGRESS_BAR.submit("[MOD_GEN] Locating Assets..", 30)
            imageset_paths, imagesetdata_paths, builderfont_paths = locate_all_assets(temporary_directory / studio_version)
            for font_parent in {p.parent for p in builderfont_paths}: shutil.copytree((temporary_directory / studio_version / font_parent), (temp_target / font_parent), dirs_exist_ok=True)
            fnd_dir = next((p for p in imageset_paths if "FoundationImages" in p.parts), None)
            uib_dir = Path("ExtraContent", "textures", "ui", "ImageSet")
            if fnd_dir: shutil.copytree((temporary_directory / studio_version / fnd_dir), (temp_target / fnd_dir), dirs_exist_ok=True)
            if (temporary_directory / studio_version / uib_dir).is_dir(): shutil.copytree((temporary_directory / studio_version / uib_dir), (temp_target / uib_dir), dirs_exist_ok=True)
            PROGRESS_BAR.submit("[MOD_GEN] Fetching Icon Map..", 35)
            fnd_lua = next((p for p in imagesetdata_paths if "FoundationImages" in p.parts), None)
            uib_lua = next((p for p in imagesetdata_paths if "FoundationImages" not in p.parts), None)
            fnd_map = get_icon_map(temporary_directory / studio_version / fnd_lua) if fnd_lua else None
            uib_map = get_icon_map(temporary_directory / studio_version / uib_lua) if uib_lua else None
            PROGRESS_BAR.submit("[MOD_GEN] Generating Image Sets..", 40)
            if fnd_map and fnd_dir: generate_imagesets((temp_target / fnd_dir), fnd_map, colors, angle)
            if uib_map and (temp_target / uib_dir).is_dir(): generate_imagesets((temp_target / uib_dir), uib_map, colors, angle)
            PROGRESS_BAR.submit("[MOD_GEN] Calculating Color Limits..", 65)
            limits = determine_color_limits(temp_target, builderfont_paths, colors, angle)
            PROGRESS_BAR.submit("[MOD_GEN] Generating Font Files..", 70)
            generate_colored_fonts(temp_target, builderfont_paths, colors, angle, limits, PROGRESS_BAR, 70, 90)
            PROGRESS_BAR.submit("[MOD_GEN] Generating Additional Files..", 90)
            generate_additional_files(temp_target, CUR_PATH_CLASS / ".." / "resources" / "additional_files", colors, angle, studio)
            if user_selected_files:
                PROGRESS_BAR.submit("[MOD_GEN] Generating User Selected Files..", 95)
                generate_user_selected_files(temp_target, colors, angle, user_selected_files)
            PROGRESS_BAR.submit("[MOD_GEN] Cleaning up..", 98)
            if not os.path.exists(os.path.join(tmpdir, name)): return {"success": False, "exception": Exception("Temporary mod folder not found after generating!")}
            shutil.move(os.path.join(tmpdir, name), res_path)
            PROGRESS_BAR.end()
        return {"success": True, "path": res_path, "limits": limits}
    except Exception as e:
        PROGRESS_BAR.submit(f"\033ERR[MOD_GEN] Something went wrong with making mod! {str(e)}", 100)
        PROGRESS_BAR.end()
        return {"success": False, "exception": str(e)}