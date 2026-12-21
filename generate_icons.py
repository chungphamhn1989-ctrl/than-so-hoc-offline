#!/usr/bin/env python3
"""Generate crisp PWA icons (192x192 and 512x512) for Tra Cuu Than So Hoc Pythagoras Offline.

Uses Pillow with 4x supersampling when available, and falls back to a pure-Python
standard-library RGBA PNG encoder/rasterizer (zlib/struct/math) with zero external
dependencies or network access.
"""

from __future__ import annotations

import math
import os
import struct
import zlib
from pathlib import Path
from typing import Tuple

BG_COLOR = (0x2C, 0x3E, 0x50, 255)        # #2C3E50 deep slate navy
BG_EDGE = (0x20, 0x2F, 0x3D, 255)         # subtle outer depth
BG_CENTER = (0x35, 0x4A, 0x5F, 255)       # subtle inner radial lift
GOLD_MAIN = (0xB8, 0x86, 0x0B, 255)       # #B8860B antique dark goldenrod
GOLD_BRIGHT = (0xD9, 0xB2, 0x4C, 255)     # warm metallic gold highlight
GOLD_SOFT = (0xE7, 0xC9, 0x73, 255)       # crisp inner edge highlight
IVORY = (0xF8, 0xF7, 0xF4, 255)           # #F8F7F4 warm off-white

Color = Tuple[int, int, int, int]


def _clamp01(v: float) -> float:
    return 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)


def _blend_pixel(dst: bytearray, idx: int, color: Color, alpha: float) -> None:
    a = _clamp01(alpha) * (color[3] / 255.0)
    if a <= 0.0:
        return
    inv = 1.0 - a
    dst[idx] = int(dst[idx] * inv + color[0] * a + 0.5)
    dst[idx + 1] = int(dst[idx + 1] * inv + color[1] * a + 0.5)
    dst[idx + 2] = int(dst[idx + 2] * inv + color[2] * a + 0.5)
    dst[idx + 3] = 255


def _dist_to_segment(
    px: float, py: float, x1: float, y1: float, x2: float, y2: float
) -> float:
    dx = x2 - x1
    dy = y2 - y1
    len_sq = dx * dx + dy * dy
    if len_sq == 0.0:
        return math.hypot(px - x1, py - y1)
    t = _clamp01(((px - x1) * dx + (py - y1) * dy) / len_sq)
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def _write_png_rgba(path: Path, size: int, pixels: bytearray) -> None:
    """Write an RGBA raw byte buffer (size x size x 4) as a valid PNG file."""

    def chunk(chunk_type: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)

    raw_rows = bytearray()
    stride = size * 4
    for y in range(size):
        raw_rows.append(0)  # filter type 0 (None)
        start = y * stride
        raw_rows.extend(pixels[start : start + stride])

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    compressed = zlib.compress(bytes(raw_rows), level=9)
    png_data = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", compressed)
        + chunk(b"IEND", b"")
    )
    path.write_bytes(png_data)


def _triangle_vertices(cx: float, cy: float, radius: float, phase_deg: float = -90.0):
    pts = []
    for k in range(3):
        angle = math.radians(phase_deg + k * 120.0)
        pts.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    return pts


def _render_with_pillow(size: int, output_path: Path) -> None:
    from PIL import Image, ImageDraw

    scale = 4
    s = size * scale
    cx = s / 2.0
    cy = s / 2.0

    # Radial gradient background (full-bleed for Android maskable icons)
    img = Image.new("RGBA", (s, s), BG_COLOR)
    bg_pixels = bytearray(s * s * 4)
    # Build small radial gradient at target resolution for speed & smoothness
    grad = Image.new("RGBA", (size, size), BG_COLOR)
    g_draw = grad.load()
    half = size / 2.0
    max_r = math.hypot(half, half)
    for y in range(size):
        for x in range(size):
            t = _clamp01(math.hypot(x + 0.5 - half, y + 0.5 - half) / max_r)
            t_smooth = t * t
            r = int(BG_CENTER[0] * (1.0 - t_smooth) + BG_EDGE[0] * t_smooth + 0.5)
            g = int(BG_CENTER[1] * (1.0 - t_smooth) + BG_EDGE[1] * t_smooth + 0.5)
            b = int(BG_CENTER[2] * (1.0 - t_smooth) + BG_EDGE[2] * t_smooth + 0.5)
            g_draw[x, y] = (r, g, b, 255)
    img = grad.resize((s, s), Image.Resampling.BILINEAR)

    draw = ImageDraw.Draw(img, "RGBA")

    # Subtle safe-zone medallion fill (#253545)
    r_outer = s * 0.365
    r_inner = s * 0.325
    r_tri = s * 0.312
    r_core = s * 0.098
    w_outer = max(4, int(round(s * 0.022)))
    w_inner = max(2, int(round(s * 0.008)))
    w_tri = max(3, int(round(s * 0.014)))
    w_fine = max(2, int(round(s * 0.007)))

    # Soft dark goldenrod halo inside safe zone
    draw.ellipse(
        (cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer),
        fill=(0x24, 0x34, 0x43, 215),
    )

    # Outer & inner gold rings
    draw.ellipse(
        (cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer),
        outline=GOLD_MAIN,
        width=w_outer,
    )
    draw.ellipse(
        (cx - r_outer + w_outer * 0.45, cy - r_outer + w_outer * 0.45,
         cx + r_outer - w_outer * 0.45, cy + r_outer - w_outer * 0.45),
        outline=(GOLD_SOFT[0], GOLD_SOFT[1], GOLD_SOFT[2], 140),
        width=max(1, int(round(s * 0.0035))),
    )
    draw.ellipse(
        (cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner),
        outline=GOLD_BRIGHT,
        width=w_inner,
    )

    # Subtle downward triad (harmony / reflection)
    down_pts = _triangle_vertices(cx, cy, r_tri * 0.90, phase_deg=90.0)
    draw.polygon(down_pts, outline=(GOLD_MAIN[0], GOLD_MAIN[1], GOLD_MAIN[2], 150))
    for i in range(3):
        p1 = down_pts[i]
        p2 = down_pts[(i + 1) % 3]
        draw.line((p1, p2), fill=(GOLD_MAIN[0], GOLD_MAIN[1], GOLD_MAIN[2], 155), width=w_fine)

    # Primary upward Pythagoras triangle
    up_pts = _triangle_vertices(cx, cy, r_tri, phase_deg=-90.0)
    for i in range(3):
        p1 = up_pts[i]
        p2 = up_pts[(i + 1) % 3]
        draw.line((p1, p2), fill=GOLD_SOFT, width=w_tri)

    # Small glowing nodes at the 3 primary vertices
    node_r = s * 0.022
    for px, py in up_pts:
        draw.ellipse(
            (px - node_r, py - node_r, px + node_r, py + node_r),
            fill=IVORY,
            outline=GOLD_MAIN,
            width=max(2, int(round(s * 0.006))),
        )

    # Subtle 3x3 numerology grid dots around centroid
    dot_step = s * 0.068
    dot_r = s * 0.011
    for row in (-1, 0, 1):
        for col in (-1, 0, 1):
            if row == 0 and col == 0:
                continue
            dx = cx + col * dot_step
            dy = cy + row * dot_step
            draw.ellipse(
                (dx - dot_r, dy - dot_r, dx + dot_r, dy + dot_r),
                fill=(GOLD_BRIGHT[0], GOLD_BRIGHT[1], GOLD_BRIGHT[2], 195),
            )

    # Center medallion (representing unity & the core number)
    draw.ellipse(
        (cx - r_core, cy - r_core, cx + r_core, cy + r_core),
        fill=(0x2C, 0x3E, 0x50, 255),
        outline=GOLD_SOFT,
        width=max(2, int(round(s * 0.009))),
    )
    inner_dot = s * 0.032
    draw.ellipse(
        (cx - inner_dot, cy - inner_dot, cx + inner_dot, cy + inner_dot),
        fill=IVORY,
    )

    # 8 cardinal tick accents on the outer ring rim
    r_tick_in = r_outer + w_outer * 0.72
    r_tick_out = r_outer + s * 0.038
    tick_r = s * 0.009
    for k in range(12):
        angle = math.radians(k * 30.0)
        tx = cx + (r_outer + s * 0.034) * math.cos(angle)
        ty = cy + (r_outer + s * 0.034) * math.sin(angle)
        if k % 3 == 0:
            draw.ellipse(
                (tx - tick_r * 1.15, ty - tick_r * 1.15, tx + tick_r * 1.15, ty + tick_r * 1.15),
                fill=GOLD_SOFT,
            )
        else:
            draw.ellipse(
                (tx - tick_r * 0.65, ty - tick_r * 0.65, tx + tick_r * 0.65, ty + tick_r * 0.65),
                fill=(GOLD_MAIN[0], GOLD_MAIN[1], GOLD_MAIN[2], 190),
            )

    final_img = img.resize((size, size), Image.Resampling.LANCZOS)
    final_img.save(output_path, format="PNG", optimize=True)


def _render_with_stdlib(size: int, output_path: Path) -> None:
    """Pure-Python anti-aliased signed-distance rasterizer (zero dependencies)."""
    pixels = bytearray(size * size * 4)
    cx = size / 2.0
    cy = size / 2.0
    max_r = math.hypot(cx, cy)

    r_outer = size * 0.365
    r_inner = size * 0.325
    r_tri = size * 0.312
    r_core = size * 0.098
    hw_outer = max(1.2, size * 0.011)
    hw_inner = max(0.7, size * 0.004)
    hw_tri = max(1.0, size * 0.007)
    hw_fine = max(0.6, size * 0.0035)
    aa = 1.0

    up_pts = _triangle_vertices(cx, cy, r_tri, phase_deg=-90.0)
    down_pts = _triangle_vertices(cx, cy, r_tri * 0.90, phase_deg=90.0)
    up_edges = [(up_pts[i], up_pts[(i + 1) % 3]) for i in range(3)]
    down_edges = [(down_pts[i], down_pts[(i + 1) % 3]) for i in range(3)]

    dot_step = size * 0.068
    dot_r = size * 0.011
    grid_dots = [
        (cx + col * dot_step, cy + row * dot_step)
        for row in (-1, 0, 1)
        for col in (-1, 0, 1)
        if not (row == 0 and col == 0)
    ]

    tick_dots = []
    for k in range(12):
        ang = math.radians(k * 30.0)
        tx = cx + (r_outer + size * 0.034) * math.cos(ang)
        ty = cy + (r_outer + size * 0.034) * math.sin(ang)
        tr = size * 0.009 * (1.15 if k % 3 == 0 else 0.65)
        tc = GOLD_SOFT if k % 3 == 0 else (GOLD_MAIN[0], GOLD_MAIN[1], GOLD_MAIN[2], 190)
        tick_dots.append((tx, ty, tr, tc))

    node_r = size * 0.022
    inner_dot_r = size * 0.032

    for y in range(size):
        py = y + 0.5
        for x in range(size):
            px = x + 0.5
            idx = (y * size + x) * 4

            # Radial gradient background
            d_center = math.hypot(px - cx, py - cy)
            t = _clamp01(d_center / max_r)
            ts = t * t
            pixels[idx] = int(BG_CENTER[0] * (1.0 - ts) + BG_EDGE[0] * ts + 0.5)
            pixels[idx + 1] = int(BG_CENTER[1] * (1.0 - ts) + BG_EDGE[1] * ts + 0.5)
            pixels[idx + 2] = int(BG_CENTER[2] * (1.0 - ts) + BG_EDGE[2] * ts + 0.5)
            pixels[idx + 3] = 255

            # Subtle disc fill inside outer ring
            disc_a = _clamp01(r_outer - d_center + 0.5)
            if disc_a > 0.0:
                _blend_pixel(pixels, idx, (0x24, 0x34, 0x43, 215), disc_a)

            # Outer & inner gold rings
            d_outer = abs(d_center - r_outer)
            ring_outer_a = _clamp01((hw_outer + aa * 0.5) - d_outer)
            if ring_outer_a > 0.0:
                _blend_pixel(pixels, idx, GOLD_MAIN, ring_outer_a)

            d_inner = abs(d_center - r_inner)
            ring_inner_a = _clamp01((hw_inner + aa * 0.5) - d_inner)
            if ring_inner_a > 0.0:
                _blend_pixel(pixels, idx, GOLD_BRIGHT, ring_inner_a)

            # Subtle downward triangle
            d_down = min(
                _dist_to_segment(px, py, p1[0], p1[1], p2[0], p2[1])
                for p1, p2 in down_edges
            )
            down_a = _clamp01((hw_fine + aa * 0.5) - d_down)
            if down_a > 0.0:
                _blend_pixel(pixels, idx, (GOLD_MAIN[0], GOLD_MAIN[1], GOLD_MAIN[2], 155), down_a)

            # Primary upward triangle
            d_up = min(
                _dist_to_segment(px, py, p1[0], p1[1], p2[0], p2[1])
                for p1, p2 in up_edges
            )
            up_a = _clamp01((hw_tri + aa * 0.5) - d_up)
            if up_a > 0.0:
                _blend_pixel(pixels, idx, GOLD_SOFT, up_a)

            # 3x3 numerology grid dots
            for gx, gy in grid_dots:
                gd = math.hypot(px - gx, py - gy)
                ga = _clamp01(dot_r - gd + 0.5)
                if ga > 0.0:
                    _blend_pixel(
                        pixels, idx, (GOLD_BRIGHT[0], GOLD_BRIGHT[1], GOLD_BRIGHT[2], 195), ga
                    )

            # Center medallion
            core_fill_a = _clamp01(r_core - d_center + 0.5)
            if core_fill_a > 0.0:
                _blend_pixel(pixels, idx, BG_COLOR, core_fill_a)
            d_core_ring = abs(d_center - r_core)
            core_ring_a = _clamp01((max(0.8, size * 0.0045) + 0.5) - d_core_ring)
            if core_ring_a > 0.0:
                _blend_pixel(pixels, idx, GOLD_SOFT, core_ring_a)
            inner_dot_a = _clamp01(inner_dot_r - d_center + 0.5)
            if inner_dot_a > 0.0:
                _blend_pixel(pixels, idx, IVORY, inner_dot_a)

            # Vertex nodes
            for vx, vy in up_pts:
                vd = math.hypot(px - vx, py - vy)
                node_fill_a = _clamp01(node_r - vd + 0.5)
                if node_fill_a > 0.0:
                    _blend_pixel(pixels, idx, IVORY, node_fill_a)
                node_ring_a = _clamp01((max(0.7, size * 0.003) + 0.5) - abs(vd - node_r))
                if node_ring_a > 0.0:
                    _blend_pixel(pixels, idx, GOLD_MAIN, node_ring_a)

            # Outer accent dots
            for tx, ty, tr, tc in tick_dots:
                td = math.hypot(px - tx, py - ty)
                ta = _clamp01(tr - td + 0.5)
                if ta > 0.0:
                    _blend_pixel(pixels, idx, tc, ta)

    _write_png_rgba(output_path, size, pixels)


def generate_icons(force_stdlib: bool = False) -> str:
    base_dir = Path(__file__).resolve().parent
    icons_dir = base_dir / "icons"
    icons_dir.mkdir(parents=True, exist_ok=True)

    use_pillow = False
    if not force_stdlib:
        try:
            import PIL  # noqa: F401
            use_pillow = True
        except ImportError:
            use_pillow = False

    engine = "Pillow (4x supersampled LANCZOS)" if use_pillow else "Pure-Python stdlib (zlib/struct)"
    for size in (192, 512):
        out_path = icons_dir / f"icon-{size}.png"
        if use_pillow:
            _render_with_pillow(size, out_path)
        else:
            _render_with_stdlib(size, out_path)
        print(f"Generated {out_path} ({size}x{size}, {out_path.stat().st_size} bytes) [{engine}]")

    return engine


if __name__ == "__main__":
    force_fb = os.environ.get("FORCE_STDLIB_PNG") == "1"
    generate_icons(force_stdlib=force_fb)
