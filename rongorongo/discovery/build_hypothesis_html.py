#!/usr/bin/env python3
"""Build a self-contained HTML explainer of the Rongorongo structural-decipherment hypothesis.

Reads:
  - rongorongo/atlas/local/atlas.sqlite (read-only)
  - rongorongo/discovery/results.json

Writes:
  - rongorongo/discovery/local/hypothesis.html
"""

from __future__ import annotations

import html
import json
import math
import os
import re
import sqlite3
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "atlas" / "local" / "atlas.sqlite"
RESULTS_PATH = ROOT / "discovery" / "results.json"
OUT_PATH = ROOT / "discovery" / "local" / "hypothesis.html"

TOKEN_RE = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?")


def svg_path_bbox(d: str) -> tuple[float, float, float, float]:
    """Compute a tight bounding box (min_x, min_y, max_x, max_y) for an SVG path `d`."""
    tokens = TOKEN_RE.findall(d)
    if not tokens:
        return (0.0, 0.0, 100.0, 100.0)

    xs: list[float] = []
    ys: list[float] = []

    def add_pt(px: float, py: float) -> None:
        xs.append(px)
        ys.append(py)

    i = 0
    n = len(tokens)
    cmd = ""
    cx, cy = 0.0, 0.0
    sx, sy = 0.0, 0.0

    def next_f() -> float:
        nonlocal i
        val = float(tokens[i])
        i += 1
        return val

    while i < n:
        tok = tokens[i]
        if tok.isalpha():
            cmd = tok
            i += 1
            if cmd in ("Z", "z"):
                cx, cy = sx, sy
                continue
        if not cmd:
            break

        if cmd == "M":
            cx, cy = next_f(), next_f()
            sx, sy = cx, cy
            add_pt(cx, cy)
            cmd = "L"
        elif cmd == "m":
            cx += next_f()
            cy += next_f()
            sx, sy = cx, cy
            add_pt(cx, cy)
            cmd = "l"
        elif cmd == "L":
            cx, cy = next_f(), next_f()
            add_pt(cx, cy)
        elif cmd == "l":
            cx += next_f()
            cy += next_f()
            add_pt(cx, cy)
        elif cmd == "H":
            cx = next_f()
            add_pt(cx, cy)
        elif cmd == "h":
            cx += next_f()
            add_pt(cx, cy)
        elif cmd == "V":
            cy = next_f()
            add_pt(cx, cy)
        elif cmd == "v":
            cy += next_f()
            add_pt(cx, cy)
        elif cmd == "C":
            x1, y1 = next_f(), next_f()
            x2, y2 = next_f(), next_f()
            x, y = next_f(), next_f()
            add_pt(x1, y1)
            add_pt(x2, y2)
            add_pt(x, y)
            cx, cy = x, y
        elif cmd == "c":
            x1, y1 = cx + next_f(), cy + next_f()
            x2, y2 = cx + next_f(), cy + next_f()
            x, y = cx + next_f(), cy + next_f()
            add_pt(x1, y1)
            add_pt(x2, y2)
            add_pt(x, y)
            cx, cy = x, y
        elif cmd == "S":
            x2, y2 = next_f(), next_f()
            x, y = next_f(), next_f()
            add_pt(x2, y2)
            add_pt(x, y)
            cx, cy = x, y
        elif cmd == "s":
            x2, y2 = cx + next_f(), cy + next_f()
            x, y = cx + next_f(), cy + next_f()
            add_pt(x2, y2)
            add_pt(x, y)
            cx, cy = x, y
        elif cmd == "Q":
            x1, y1 = next_f(), next_f()
            x, y = next_f(), next_f()
            add_pt(x1, y1)
            add_pt(x, y)
            cx, cy = x, y
        elif cmd == "q":
            x1, y1 = cx + next_f(), cy + next_f()
            x, y = cx + next_f(), cy + next_f()
            add_pt(x1, y1)
            add_pt(x, y)
            cx, cy = x, y
        elif cmd == "T":
            x, y = next_f(), next_f()
            add_pt(x, y)
            cx, cy = x, y
        elif cmd == "t":
            cx += next_f()
            cy += next_f()
            add_pt(cx, cy)
        elif cmd == "A":
            _rx, _ry, _rot, _laf, _sf = next_f(), next_f(), next_f(), next_f(), next_f()
            x, y = next_f(), next_f()
            add_pt(x, y)
            cx, cy = x, y
        elif cmd == "a":
            _rx, _ry, _rot, _laf, _sf = next_f(), next_f(), next_f(), next_f(), next_f()
            cx += next_f()
            cy += next_f()
            add_pt(cx, cy)
        else:
            break

    if not xs or not ys:
        return (0.0, 0.0, 100.0, 100.0)
    return (min(xs), min(ys), max(xs), max(ys))


def glyph_svg(
    d: str,
    *,
    width: int = 48,
    height: int = 64,
    fill: str = "#1f1c18",
    cls: str = "glyph-svg",
    pad_frac: float = 0.08,
) -> str:
    """Render a normalized inline <svg> for a Barthel path `d`."""
    min_x, min_y, max_x, max_y = svg_path_bbox(d)
    w = max(max_x - min_x, 1.0)
    h = max(max_y - min_y, 1.0)
    pad_x = w * pad_frac
    pad_y = h * pad_frac
    vb = f"{min_x - pad_x:.2f} {min_y - pad_y:.2f} {w + 2 * pad_x:.2f} {h + 2 * pad_y:.2f}"
    return (
        f'<svg class="{cls}" viewBox="{vb}" width="{width}" height="{height}" '
        f'preserveAspectRatio="xMidYMid meet" aria-hidden="true">'
        f'<path d="{html.escape(d, quote=True)}" fill="{fill}"/>'
        f"</svg>"
    )


def glyph_group_in_canvas(
    d: str,
    x: float,
    y: float,
    box_w: float,
    box_h: float,
    fill: str = "#1f1c18",
) -> str:
    """Return an SVG <g> that places and scales path `d` centered inside (x, y, box_w, box_h)."""
    min_x, min_y, max_x, max_y = svg_path_bbox(d)
    w = max(max_x - min_x, 1.0)
    h = max(max_y - min_y, 1.0)
    scale = min(box_w / w, box_h / h)
    tx = x + (box_w - w * scale) / 2.0 - min_x * scale
    ty = y + (box_h - h * scale) / 2.0 - min_y * scale
    return (
        f'<g transform="translate({tx:.2f},{ty:.2f}) scale({scale:.4f})">'
        f'<path d="{html.escape(d, quote=True)}" fill="{fill}"/>'
        f"</g>"
    )


def fetch_exemplar(cur: sqlite3.Cursor, code: int, line_prefix: str = "barthel/%") -> str:
    """Fetch a clean Barthel SVG path `d` for `code`, preferring `line_prefix`."""
    row = cur.execute(
        """
        SELECT drawing FROM marks
        WHERE code = ? AND line LIKE ? AND drawing IS NOT NULL AND length(drawing) > 80
        ORDER BY length(drawing) DESC
        LIMIT 1
        """,
        (code, line_prefix),
    ).fetchone()
    if row:
        return row[0]
    row = cur.execute(
        """
        SELECT drawing FROM marks
        WHERE code = ? AND drawing IS NOT NULL AND length(drawing) > 50
        ORDER BY length(drawing) DESC
        LIMIT 1
        """,
        (code,),
    ).fetchone()
    if not row:
        raise RuntimeError(f"No drawing found for code {code}")
    return row[0]


def fetch_line_slice(
    cur: sqlite3.Cursor, line_id: str, seq_start: int, seq_end: int
) -> list[dict[str, Any]]:
    rows = cur.execute(
        """
        SELECT seq, code, raw, drawing
        FROM marks
        WHERE line = ? AND seq BETWEEN ? AND ?
        ORDER BY seq
        """,
        (line_id, seq_start, seq_end),
    ).fetchall()
    return [
        {"seq": r[0], "code": r[1], "raw": r[2], "drawing": r[3] or ""}
        for r in rows
    ]


def build_staff_frame_svg(
    ia04_slice: list[dict[str, Any]],
    ia03_slice: list[dict[str, Any]],
    ia08_slice: list[dict[str, Any]],
) -> str:
    """Build Section 2 annotated SVG diagram for Santiago Staff frames & 28.76 comparison."""
    # Filter out 999 (damaged/lacuna dot) in Ia03 display or show it as a subtle lacuna marker
    w_total = 960
    h_total = 490

    parts: list[str] = [
        f'<svg class="diagram-svg" viewBox="0 0 {w_total} {h_total}" role="img" '
        f'aria-label="Annotated Santiago Staff frame passages Ia04, Ia03, and Ia08">',
        """
        <defs>
          <marker id="arr-gold" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#a66d1f"/>
          </marker>
          <marker id="arr-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#9e3623"/>
          </marker>
          <marker id="arr-teal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#1d5b6e"/>
          </marker>
          <marker id="arr-plum" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#553c7b"/>
          </marker>
        </defs>
        """,
    ]

    # --- Panel A: Ia03 seq 25-30 (complete [76] -> [532a] -> [244] -> [90] -> [76] frame) ---
    parts.append(
        '<rect x="12" y="12" width="936" height="232" rx="12" fill="#fffdf8" stroke="#e2d7c5" stroke-width="1.2"/>'
    )
    parts.append(
        '<text x="32" y="38" font-family="system-ui, sans-serif" font-size="12" font-weight="700" '
        'letter-spacing="0.06em" fill="#6b5e4c">SANTIAGO STAFF · Ia03 (seq 25–30) — FULL [76] · [532] · [INTERIOR] · [90] · [76] FRAME</text>'
    )

    ia03_display = [m for m in ia03_slice if m["code"] != 999]
    slot_x = [88, 250, 440, 640, 800]
    role_colors = {
        76: ("#a66d1f", "#fdf5e6"),
        532: ("#9e3623", "#fceee9"),
        244: ("#553c7b", "#f3eff9"),
        90: ("#1d5b6e", "#eaf4f7"),
    }
    for idx, m in enumerate(ia03_display):
        cx = slot_x[idx]
        cy = 104
        stroke_c, bg_c = role_colors.get(m["code"], ("#6b5e4c", "#f6f1e7"))
        parts.append(
            f'<rect x="{cx - 40}" y="{cy - 44}" width="80" height="88" rx="10" '
            f'fill="{bg_c}" stroke="{stroke_c}" stroke-width="1.6"/>'
        )
        parts.append(glyph_group_in_canvas(m["drawing"], cx - 30, cy - 36, 60, 72, fill="#1f1c18"))
        parts.append(
            f'<text x="{cx}" y="{cy + 62}" text-anchor="middle" font-family="ui-monospace, monospace" '
            f'font-size="12" font-weight="700" fill="{stroke_c}">{html.escape(m["raw"])}</text>'
        )
        if idx < len(ia03_display) - 1:
            nx = slot_x[idx + 1]
            parts.append(
                f'<line x1="{cx + 46}" y1="{cy}" x2="{nx - 48}" y2="{cy}" '
                f'stroke="#c7baa5" stroke-width="1.5" stroke-dasharray="3,3"/>'
            )

    # Curved annotation arrows for Panel A
    # h76 left
    parts.append(
        '<path d="M 88,205 C 88,185 88,180 88,170" fill="none" stroke="#a66d1f" stroke-width="1.8" marker-end="url(#arr-gold)"/>'
    )
    parts.append(
        '<rect x="26" y="206" width="136" height="26" rx="13" fill="#a66d1f"/>'
        '<text x="94" y="223" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11" font-weight="600" fill="#fff">h76 · Frame Boundary</text>'
    )
    # h532 opener
    parts.append(
        '<path d="M 250,205 C 250,185 250,180 250,170" fill="none" stroke="#9e3623" stroke-width="1.8" marker-end="url(#arr-red)"/>'
    )
    parts.append(
        '<rect x="174" y="206" width="166" height="26" rx="13" fill="#9e3623"/>'
        '<text x="257" y="223" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11" font-weight="600" fill="#fff">h532 · Opener (+2.02 bits)</text>'
    )
    # interior 244
    parts.append(
        '<path d="M 440,205 C 440,185 440,180 440,170" fill="none" stroke="#553c7b" stroke-width="1.8" marker-end="url(#arr-plum)"/>'
    )
    parts.append(
        '<rect x="352" y="206" width="178" height="26" rx="13" fill="#553c7b"/>'
        '<text x="441" y="223" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11" font-weight="600" fill="#fff">Variable Interior / Tail Slot</text>'
    )
    # h90 closer
    parts.append(
        '<path d="M 640,205 C 640,185 640,180 640,170" fill="none" stroke="#1d5b6e" stroke-width="1.8" marker-end="url(#arr-teal)"/>'
    )
    parts.append(
        '<rect x="556" y="206" width="166" height="26" rx="13" fill="#1d5b6e"/>'
        '<text x="639" y="223" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11" font-weight="600" fill="#fff">h90 · Closer (−1.14 bits)</text>'
    )
    # h76 right
    parts.append(
        '<path d="M 800,205 C 800,185 800,180 800,170" fill="none" stroke="#a66d1f" stroke-width="1.8" marker-end="url(#arr-gold)"/>'
    )
    parts.append(
        '<rect x="738" y="206" width="136" height="26" rx="13" fill="#a66d1f"/>'
        '<text x="806" y="223" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11" font-weight="600" fill="#fff">h76 · Frame Boundary</text>'
    )

    # --- Panel B (bottom left): Ia04 seq 39-44 ---
    parts.append(
        '<rect x="12" y="260" width="492" height="218" rx="12" fill="#fffdf8" stroke="#e2d7c5" stroke-width="1.2"/>'
    )
    parts.append(
        '<text x="32" y="286" font-family="system-ui, sans-serif" font-size="11.5" font-weight="700" '
        'letter-spacing="0.06em" fill="#6b5e4c">SANTIAGO STAFF · Ia04 (seq 39–44) — MULTI-SIGN INTERIOR</text>'
    )
    ia04_x = [62, 138, 214, 290, 366, 442]
    for idx, m in enumerate(ia04_slice[:6]):
        cx = ia04_x[idx]
        cy = 348
        if m["code"] == 76:
            sc, bg = "#a66d1f", "#fdf5e6"
        elif m["code"] in (530, 532):
            sc, bg = "#9e3623", "#fceee9"
        else:
            sc, bg = "#553c7b", "#f3eff9"
        parts.append(
            f'<rect x="{cx - 30}" y="{cy - 36}" width="60" height="72" rx="8" '
            f'fill="{bg}" stroke="{sc}" stroke-width="1.4"/>'
        )
        parts.append(glyph_group_in_canvas(m["drawing"], cx - 23, cy - 29, 46, 58, fill="#1f1c18"))
        parts.append(
            f'<text x="{cx}" y="{cy + 52}" text-anchor="middle" font-family="ui-monospace, monospace" '
            f'font-size="11" font-weight="700" fill="{sc}">{html.escape(m["raw"])}</text>'
        )
    parts.append(
        '<path d="M 214,412 L 214,426 L 366,426 L 366,412" fill="none" stroke="#553c7b" stroke-width="1.5"/>'
        '<text x="290" y="446" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11" '
        'font-weight="600" fill="#553c7b">Variable interior payload (070 · 631 · 499) framed by 076 + 532</text>'
    )

    # --- Panel C (bottom right): Ia08 seq 127-130 (28.76 — 11 — 76) ---
    parts.append(
        '<rect x="520" y="260" width="428" height="218" rx="12" fill="#fffdf8" stroke="#e2d7c5" stroke-width="1.2"/>'
    )
    parts.append(
        '<text x="540" y="286" font-family="system-ui, sans-serif" font-size="11.5" font-weight="700" '
        'letter-spacing="0.06em" fill="#6b5e4c">Ia08 (seq 127–130) · 28.76 — 11 — 76 BOUNDARY TEST</text>'
    )
    # Joined box around 028 + 076
    parts.append(
        '<rect x="548" y="308" width="154" height="82" rx="10" fill="#fdf5e6" stroke="#a66d1f" stroke-width="1.8" stroke-dasharray="4,3"/>'
    )
    ia08_x = [588, 662, 774, 868]
    for idx, m in enumerate(ia08_slice[:4]):
        cx = ia08_x[idx]
        cy = 348
        if m["code"] == 76:
            sc, bg = "#a66d1f", "#fffaf0"
        else:
            sc, bg = "#6b5e4c", "#f6f1e7"
        parts.append(
            f'<rect x="{cx - 30}" y="{cy - 34}" width="60" height="68" rx="8" '
            f'fill="{bg}" stroke="{sc}" stroke-width="1.4"/>'
        )
        parts.append(glyph_group_in_canvas(m["drawing"], cx - 23, cy - 27, 46, 54, fill="#1f1c18"))
        parts.append(
            f'<text x="{cx}" y="{cy + 50}" text-anchor="middle" font-family="ui-monospace, monospace" '
            f'font-size="11" font-weight="700" fill="{sc}">{html.escape(m["raw"])}</text>'
        )

    parts.append(
        '<path d="M 625,436 C 625,418 625,410 625,396" fill="none" stroke="#a66d1f" stroke-width="1.6" marker-end="url(#arr-gold)"/>'
        '<text x="625" y="452" text-anchor="middle" font-family="system-ui, sans-serif" font-size="10.8" font-weight="600" fill="#a66d1f">'
        '28.76 right-attaches (widens 1.4–1.6×)</text>'
        '<path d="M 868,436 C 868,418 868,410 868,396" fill="none" stroke="#6b5e4c" stroke-width="1.6" marker-end="url(#arr-gold)"/>'
        '<text x="845" y="452" text-anchor="middle" font-family="system-ui, sans-serif" font-size="10.8" font-weight="600" fill="#6b5e4c">'
        'Standalone 76</text>'
    )

    parts.append("</svg>")
    return "\n".join(parts)


def build_spectrum_svg(
    rr_items: list[dict[str, Any]],
    rn_items: list[dict[str, Any]],
) -> str:
    """Build Section 3 horizontal directional-grammar spectrum with real SVG glyphs."""
    w_total = 960
    h_total = 350
    x_left = 70.0
    x_right = 890.0
    v_min, v_max = -2.6, 3.0

    def x_of(val: float) -> float:
        return x_left + (val - v_min) / (v_max - v_min) * (x_right - x_left)

    zero_x = x_of(0.0)

    parts: list[str] = [
        f'<svg class="diagram-svg" viewBox="0 0 {w_total} {h_total}" role="img" '
        f'aria-label="Directional grammar spectrum from enclitics to proclitics">',
        '<rect x="12" y="10" width="936" height="330" rx="12" fill="#fffdf8" stroke="#e2d7c5" stroke-width="1.2"/>',
        # Shaded regions
        f'<rect x="{x_left:.1f}" y="36" width="{zero_x - x_left:.1f}" height="180" fill="#eaf4f7" opacity="0.55"/>',
        f'<rect x="{zero_x:.1f}" y="36" width="{x_right - zero_x:.1f}" height="180" fill="#fceee9" opacity="0.55"/>',
        # Labels for halves
        f'<text x="{x_left + 12:.1f}" y="56" font-family="system-ui, sans-serif" font-size="11.5" font-weight="700" fill="#1d5b6e">'
        '← PRE-RESTRICTED / ENCLITIC (H_right − H_left &lt; 0)</text>',
        f'<text x="{x_right - 12:.1f}" y="56" text-anchor="end" font-family="system-ui, sans-serif" font-size="11.5" font-weight="700" fill="#9e3623">'
        'PROCLITIC / OPENER (H_right − H_left &gt; 0) →</text>',
        # Axis line & zero line
        f'<line x1="{x_left:.1f}" y1="216" x2="{x_right:.1f}" y2="216" stroke="#8c7d68" stroke-width="1.5"/>',
        f'<line x1="{zero_x:.1f}" y1="36" x2="{zero_x:.1f}" y2="306" stroke="#8c7d68" stroke-width="1.4" stroke-dasharray="4,4"/>',
    ]

    for tick in (-2.0, -1.0, 0.0, 1.0, 2.0, 3.0):
        tx = x_of(tick)
        parts.append(f'<line x1="{tx:.1f}" y1="212" x2="{tx:.1f}" y2="221" stroke="#8c7d68" stroke-width="1.2"/>')
        lbl = f"{tick:+.0f}" if tick != 0 else "0"
        parts.append(
            f'<text x="{tx:.1f}" y="236" text-anchor="middle" font-family="ui-monospace, monospace" '
            f'font-size="11" fill="#6b5e4c">{lbl} bits</text>'
        )

    # Place Rongorongo glyphs with slight vertical stagger for close positive values
    stagger_y = {
        "h381": 110,
        "h90": 152,
        "h4": 106,
        "h200": 152,
        "h61": 154,
        "h10": 102,
        "h6": 154,
        "h63": 102,
        "h532": 124,
    }
    for item in rr_items:
        val = item["delta"]
        cx = x_of(val)
        cy = stagger_y.get(item["token"], 124)
        color = "#1d5b6e" if val < 0 else "#9e3623"
        bg = "#ffffff"
        parts.append(
            f'<line x1="{cx:.1f}" y1="{cy + 26}" x2="{cx:.1f}" y2="216" stroke="{color}" stroke-width="1.2" opacity="0.65"/>'
            f'<circle cx="{cx:.1f}" cy="216" r="4" fill="{color}"/>'
            f'<rect x="{cx - 24:.1f}" y="{cy - 28}" width="48" height="54" rx="8" fill="{bg}" stroke="{color}" stroke-width="1.5"/>'
        )
        parts.append(glyph_group_in_canvas(item["drawing"], cx - 18, cy - 23, 36, 40, fill="#1f1c18"))
        parts.append(
            f'<text x="{cx:.1f}" y="{cy - 33}" text-anchor="middle" font-family="ui-monospace, monospace" '
            f'font-size="10.5" font-weight="700" fill="{color}">{item["token"]} ({val:+.2f})</text>'
        )

    # Parallel Rapa Nui reference strip
    parts.append(
        '<text x="32" y="266" font-family="system-ui, sans-serif" font-size="11" font-weight="700" '
        'letter-spacing="0.05em" fill="#6b5e4c">RAPA NUI REFERENCE (STRUCTURAL ANALOGY ONLY — NOT PHONETIC EQUATION)</text>'
    )
    parts.append(
        f'<line x1="{x_left:.1f}" y1="292" x2="{x_right:.1f}" y2="292" stroke="#d4c7b3" stroke-width="1.2"/>'
    )
    for item in rn_items:
        val = item["asymmetry"]
        cx = x_of(val)
        color = "#1d5b6e" if val < 0 else "#9e3623"
        parts.append(
            f'<circle cx="{cx:.1f}" cy="292" r="4.5" fill="{color}"/>'
            f'<rect x="{cx - 26:.1f}" y="302" width="52" height="22" rx="11" fill="{color}" opacity="0.12" stroke="{color}" stroke-width="1"/>'
            f'<text x="{cx:.1f}" y="317" text-anchor="middle" font-family="ui-monospace, monospace" '
            f'font-size="11" font-weight="700" fill="{color}">{item["token"]} {val:+.2f}</text>'
        )

    parts.append("</svg>")
    return "\n".join(parts)


def build_mamari_lunar_svg(
    ca07_tail: list[dict[str, Any]],
    ca08_head: list[dict[str, Any]],
) -> str:
    """Build Section 4 annotated SVG for Mamari Ca7 -> Ca8 crescent run + divider."""
    w_total = 960
    h_total = 250
    parts: list[str] = [
        f'<svg class="diagram-svg" viewBox="0 0 {w_total} {h_total}" role="img" '
        f'aria-label="Mamari lunar sequence Ca7 to Ca8 showing five 040 crescents across the line break">',
        """
        <defs>
          <marker id="arr-lunar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#1d5b6e"/>
          </marker>
          <marker id="arr-div" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#a66d1f"/>
          </marker>
        </defs>
        """,
        '<rect x="12" y="10" width="936" height="230" rx="12" fill="#fffdf8" stroke="#e2d7c5" stroke-width="1.2"/>',
        '<text x="32" y="36" font-family="system-ui, sans-serif" font-size="11.5" font-weight="700" '
        'letter-spacing="0.06em" fill="#6b5e4c">MAMARI (TABLET C) · Ca07 (seq 41–44) → LINE BREAK → Ca08 (seq 1–11)</text>',
    ]

    # Combine: 2 context marks from Ca07 (41,42) + 2 crescents (43,44) + line break + 3 crescents (1,2,3) + 8 divider marks (4..11)
    # Total 15 glyphs
    all_marks = [(m, "Ca07") for m in ca07_tail] + [(m, "Ca08") for m in ca08_head]
    x_cur = 42.0
    step = 56.0
    break_x = 0.0

    for idx, (m, line_lbl) in enumerate(all_marks):
        if idx == 4:
            break_x = x_cur + 8
            x_cur += 26
        cx = x_cur + 22
        cy = 112
        if m["code"] == 40:
            sc, bg = "#1d5b6e", "#eaf4f7"
        elif idx >= 7:
            sc, bg = "#a66d1f", "#fdf5e6"
        else:
            sc, bg = "#b8ab96", "#f6f1e7"
        parts.append(
            f'<rect x="{cx - 23}" y="{cy - 34}" width="46" height="68" rx="7" '
            f'fill="{bg}" stroke="{sc}" stroke-width="1.4"/>'
        )
        parts.append(glyph_group_in_canvas(m["drawing"], cx - 18, cy - 28, 36, 56, fill="#1f1c18"))
        parts.append(
            f'<text x="{cx}" y="{cy + 49}" text-anchor="middle" font-family="ui-monospace, monospace" '
            f'font-size="10" font-weight="700" fill="{sc}">{html.escape(m["raw"])}</text>'
        )
        x_cur += step

    # Line break dashed vertical separator
    parts.append(
        f'<line x1="{break_x:.1f}" y1="54" x2="{break_x:.1f}" y2="176" stroke="#9e3623" stroke-width="1.8" stroke-dasharray="4,3"/>'
        f'<rect x="{break_x - 36:.1f}" y="48" width="72" height="18" rx="9" fill="#9e3623"/>'
        f'<text x="{break_x:.1f}" y="61" text-anchor="middle" font-family="system-ui, sans-serif" font-size="9.5" font-weight="700" fill="#fff">Ca07 → Ca08</text>'
    )

    # Bracket under the 5 crescents (idx 2,3 and 4,5,6)
    parts.append(
        '<path d="M 154,174 L 154,188 L 460,188 L 460,174" fill="none" stroke="#1d5b6e" stroke-width="1.8"/>'
        '<path d="M 307,188 L 307,204" fill="none" stroke="#1d5b6e" stroke-width="1.8" marker-end="url(#arr-lunar)"/>'
        '<rect x="172" y="206" width="270" height="24" rx="12" fill="#1d5b6e"/>'
        '<text x="307" y="222" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11" font-weight="600" fill="#fff">'
        'Restored 040 × 5 crescent run across line break</text>'
    )

    # Bracket under the repeating divider (idx 7..14)
    parts.append(
        '<path d="M 484,174 L 484,188 L 916,188 L 916,174" fill="none" stroke="#a66d1f" stroke-width="1.8"/>'
        '<path d="M 700,188 L 700,204" fill="none" stroke="#a66d1f" stroke-width="1.8" marker-end="url(#arr-div)"/>'
        '<rect x="556" y="206" width="288" height="24" rx="12" fill="#a66d1f"/>'
        '<text x="700" y="222" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11" font-weight="600" fill="#fff">'
        'Repeating lunar-calendar divider (390 · 41 · 378 · ...)</text>'
    )

    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    with RESULTS_PATH.open("r", encoding="utf-8") as f:
        res = json.load(f)

    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    cur = conn.cursor()

    # Exact metrics from results.json
    e1 = res["experiment_1_core_vs_tail"]
    inv = e1["inventory"]
    loc_core = e1["object_localization"]["core_summary"]
    loc_tail = e1["object_localization"]["tail_summary"]
    pos_core = e1["positional_ligature"]["core"]
    pos_tail = e1["positional_ligature"]["tail"]
    ink = e1["visual_similarity"]["ink_coverage"]
    size_ratio_pct = (ink["tail_mean_bbox_area"] / ink["core_mean_bbox_area"] - 1.0) * 100.0

    e2b = res["experiment_2_segmentation_and_particles"]["part_b_particles"]
    repl = e2b["replication_cluster01_vs_isolated"]
    repl_excl_i = repl["excl_staff_I"]

    # Fetch real Barthel SVG paths for Section 1 Core & Tail examples
    core_examples = [
        ("h6", 6, "barthel/%", "Proclitic (+0.78)"),
        ("h10", 10, "barthel/%", "Proclitic (+0.68)"),
        ("h76", 76, "barthel/I%", "Frame boundary"),
        ("h200", 200, "barthel/%", "Enclitic (−0.75)"),
        ("h532", 532, "barthel/I%", "Opener (+2.02)"),
    ]
    tail_examples = [
        ("h760", 760, "barthel/C%", "Mamari (C)"),
        ("h124", 124, "barthel/G%", "Small Santiago (G)"),
        ("h451", 451, "barthel/I%", "Santiago Staff (I)"),
    ]

    core_cards_html = []
    for label, code, pref, note in core_examples:
        d = fetch_exemplar(cur, code, pref)
        core_cards_html.append(
            f'<div class="glyph-chip core-chip">'
            f'{glyph_svg(d, width=44, height=58, fill="#1f1c18")}'
            f'<div class="chip-code">{label}</div>'
            f'<div class="chip-note">{note}</div>'
            f"</div>"
        )

    tail_cards_html = []
    for label, code, pref, note in tail_examples:
        d = fetch_exemplar(cur, code, pref)
        tail_cards_html.append(
            f'<div class="glyph-chip tail-chip">'
            f'{glyph_svg(d, width=52, height=66, fill="#1f1c18")}'
            f'<div class="chip-code">{label}</div>'
            f'<div class="chip-note">{note}</div>'
            f"</div>"
        )

    # Section 2: Staff passages
    ia04_slice = fetch_line_slice(cur, "barthel/Ia04", 39, 44)
    ia03_slice = fetch_line_slice(cur, "barthel/Ia03", 25, 30)
    ia08_slice = fetch_line_slice(cur, "barthel/Ia08", 127, 130)
    staff_svg = build_staff_frame_svg(ia04_slice, ia03_slice, ia08_slice)

    # Section 3: Directional grammar spectrum
    wanted_rr = ["h381", "h90", "h4", "h200", "h61", "h10", "h6", "h63", "h532"]
    rr_lookup = {r["token"]: r for r in e2b["rongorongo_top30_and_highlights"]}
    rr_items = []
    for tok in wanted_rr:
        row = rr_lookup[tok]
        code = int(tok[1:])
        rr_items.append(
            {
                "token": tok,
                "delta": row["H_right"] - row["H_left"],
                "drawing": fetch_exemplar(cur, code),
            }
        )
    wanted_rn = ["o", "i", "ki", "he", "te"]
    rn_lookup = {r["token"]: r for r in e2b["rapanui_word_space"]}
    rn_items = [rn_lookup[t] for t in wanted_rn]
    spectrum_svg = build_spectrum_svg(rr_items, rn_items)

    # Section 4: Mamari lunar sequence
    ca07_tail = fetch_line_slice(cur, "barthel/Ca07", 41, 44)
    ca08_head = fetch_line_slice(cur, "barthel/Ca08", 1, 11)
    mamari_svg = build_mamari_lunar_svg(ca07_tail, ca08_head)

    conn.close()

    page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Rongorongo — Structural-Decipherment Hypothesis</title>
<style>
  :root {{
    --bg: #f6f1e7;
    --card: #fffdf8;
    --ink: #1f1c18;
    --muted: #6b5e4c;
    --border: #e2d7c5;
    --red: #9e3623;
    --teal: #1d5b6e;
    --gold: #a66d1f;
    --plum: #553c7b;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    line-height: 1.55;
  }}
  .wrap {{
    max-width: 1020px;
    margin: 0 auto;
    padding: 36px 24px 64px;
  }}
  header {{
    border-bottom: 2px solid var(--ink);
    padding-bottom: 20px;
    margin-bottom: 32px;
  }}
  .kicker {{
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--red);
    margin-bottom: 6px;
  }}
  h1 {{
    font-family: Georgia, "Iowan Old Style", "Times New Roman", serif;
    font-size: 34px;
    line-height: 1.18;
    margin: 0 0 10px;
    letter-spacing: -0.01em;
  }}
  .subtitle {{
    color: var(--muted);
    font-size: 16px;
    max-width: 780px;
    margin: 0;
  }}
  .kpi-strip {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    margin-top: 20px;
  }}
  .kpi {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 12px 14px;
  }}
  .kpi-val {{
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 20px;
    font-weight: 700;
    color: var(--ink);
  }}
  .kpi-lbl {{
    font-size: 12px;
    color: var(--muted);
  }}
  section {{
    margin-bottom: 40px;
  }}
  .sec-head {{
    display: flex;
    align-items: baseline;
    gap: 12px;
    margin-bottom: 12px;
  }}
  .sec-num {{
    font-family: ui-monospace, monospace;
    font-size: 12px;
    font-weight: 700;
    color: #fff;
    background: var(--ink);
    padding: 2px 8px;
    border-radius: 999px;
  }}
  h2 {{
    font-family: Georgia, "Iowan Old Style", serif;
    font-size: 23px;
    margin: 0;
  }}
  .sec-lead {{
    color: var(--muted);
    margin: 0 0 16px;
    font-size: 15px;
  }}
  .two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 18px;
  }}
  .card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 20px;
  }}
  .card h3 {{
    margin: 0 0 6px;
    font-size: 17px;
  }}
  .badge-core {{ color: var(--teal); }}
  .badge-tail {{ color: var(--plum); }}
  .stat-list {{
    margin: 12px 0 16px;
    padding-left: 18px;
    font-size: 14px;
  }}
  .stat-list li {{ margin-bottom: 5px; }}
  .glyph-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 12px;
  }}
  .glyph-chip {{
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 8px 10px;
    border-radius: 10px;
    border: 1px solid var(--border);
    background: #faf6ee;
    min-width: 80px;
  }}
  .core-chip {{ border-color: #b7d3dc; background: #f2f8fa; }}
  .tail-chip {{ border-color: #cfc1e3; background: #f6f2fb; }}
  .chip-code {{
    font-family: ui-monospace, monospace;
    font-size: 12px;
    font-weight: 700;
    margin-top: 4px;
  }}
  .chip-note {{
    font-size: 10.5px;
    color: var(--muted);
    text-align: center;
  }}
  .diagram-svg {{
    width: 100%;
    height: auto;
    display: block;
  }}
  .callout-warn {{
    background: #fdf5e6;
    border-left: 4px solid var(--gold);
    padding: 12px 16px;
    border-radius: 0 10px 10px 0;
    font-size: 14px;
    margin-top: 14px;
  }}
  .score-col {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 18px 20px;
  }}
  .score-col.established {{ border-top: 4px solid var(--teal); }}
  .score-col.open {{ border-top: 4px solid var(--red); }}
  .score-col ul {{
    margin: 10px 0 0;
    padding-left: 18px;
    font-size: 14px;
  }}
  .score-col li {{ margin-bottom: 7px; }}
  footer {{
    border-top: 1px solid var(--border);
    padding-top: 16px;
    font-size: 12px;
    color: var(--muted);
  }}
  @media (max-width: 780px) {{
    .two-col, .kpi-strip {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="kicker">Rongorongo Corpus Analysis · Structural-Decipherment Hypothesis</div>
    <h1>A Mixed Logosyllabic / Morphosyllabic Script with Productive Directional Grammar</h1>
    <p class="subtitle">
      Quantitative structure across {inv['n_tokens']:,} tokens ({inv['n_types']} grapheme types, {e1['object_localization']['n_tablets']} tablets)
      rendered directly from Barthel SVG vector paths in <code>atlas.sqlite</code> and exact statistics in <code>results.json</code>.
    </p>
    <div class="kpi-strip">
      <div class="kpi"><div class="kpi-val">{inv['core_types']} / {inv['tail_types']}</div><div class="kpi-lbl">Core vs. Tail sign types</div></div>
      <div class="kpi"><div class="kpi-val">{inv['core_coverage']*100:.1f}% / {inv['tail_coverage']*100:.1f}%</div><div class="kpi-lbl">Core vs. Tail token share</div></div>
      <div class="kpi"><div class="kpi-val">r = {repl_excl_i['pearson_r']:.2f}</div><div class="kpi-lbl">Cross-tablet asymmetry (excl. Staff)</div></div>
      <div class="kpi"><div class="kpi-val">0</div><div class="kpi-lbl">Confirmed phonetic values</div></div>
    </div>
  </header>

  <!-- SECTION 1 -->
  <section id="sec-1">
    <div class="sec-head">
      <span class="sec-num">01</span>
      <h2>The Big Picture: Core vs. Tail Architecture</h2>
    </div>
    <p class="sec-lead">
      A frequency cutoff defines a compact, high-frequency <strong>Core</strong> that shows directional asymmetry and often fuses into ligatures,
      and a long <strong>Tail</strong> of visually larger, standalone, tablet-localized signs whose linguistic role remains unknown.
    </p>
    <div class="two-col">
      <div class="card">
        <h3 class="badge-core">Core Inventory — {inv['core_types']} signs ({inv['core_coverage']*100:.1f}% of corpus)</h3>
        <ul class="stat-list">
          <li><strong>{inv['core_tokens']:,} tokens</strong> (count &ge; {inv['core_min_count']} each; 0 hapaxes).</li>
          <li><strong>Compact &amp; ligature-forming:</strong> mean bbox area {ink['core_mean_bbox_area']:.1f} px²; only <strong>{pos_core['nonsplit_standalone_rate']*100:.1f}%</strong> standalone (non-split), <strong>{pos_core['nonsplit_part_gt_1_rate']*100:.1f}%</strong> in multi-part ligatures.</li>
          <li><strong>Broadly distributed:</strong> mean max tablet share <strong>{loc_core['mean_obs_max_share_ge2']:.3f}</strong>; carries consistent directional asymmetry across unrelated tablets.</li>
        </ul>
        <div class="glyph-row">{''.join(core_cards_html)}</div>
      </div>

      <div class="card">
        <h3 class="badge-tail">Tail Inventory — {inv['tail_types']} signs ({inv['tail_coverage']*100:.1f}% of corpus)</h3>
        <ul class="stat-list">
          <li><strong>{inv['tail_tokens']:,} tokens</strong> (count &le; {inv['tail_max_count']}; {loc_tail['n_hapaxes']} hapaxes).</li>
          <li><strong>+{size_ratio_pct:.1f}% larger &amp; standalone:</strong> mean bbox area {ink['tail_mean_bbox_area']:.1f} px² (<em>p</em> = {ink['area_mannwhitney_p']:.4f}); <strong>{pos_tail['nonsplit_standalone_rate']*100:.1f}%</strong> standalone (nearly 2&times; Core's overall {pos_core['standalone_rate_all']*100:.1f}% vs. {pos_tail['standalone_rate_all']*100:.1f}%).</li>
          <li><strong>~2&times; tablet-localized:</strong> mean max tablet share <strong>{loc_tail['mean_obs_max_share_ge2']:.3f}</strong> vs. Core {loc_core['mean_obs_max_share_ge2']:.3f} (Mann-Whitney <em>p</em> = {e1['object_localization']['tail_vs_core_mannwhitney']['delta_max_share_p']:.4f}).</li>
        </ul>
        <div class="glyph-row">{''.join(tail_cards_html)}</div>
      </div>
    </div>
  </section>

  <!-- SECTION 2 -->
  <section id="sec-2">
    <div class="sec-head">
      <span class="sec-num">02</span>
      <h2>Annotated Real Passage: Santiago Staff Frames (Ia03 · Ia04 · Ia08)</h2>
    </div>
    <p class="sec-lead">
      On the Santiago Staff (Tablet I), repeating <code>h76</code> frame boundaries bracket structured phrases opened by proclitic
      <code>h532</code>/<code>530</code> (<strong>+2.02 bits</strong>), filled by a variable interior / Tail logogram slot, and closed by enclitic
      <code>h90</code> (<strong>&minus;1.14 bits</strong>). Comparing <code>28.76 — 11 — 76</code> shows <code>h76</code> attaching rightward and widening 1.4–1.6&times; when joined.
    </p>
    {staff_svg}
  </section>

  <!-- SECTION 3 -->
  <section id="sec-3">
    <div class="sec-head">
      <span class="sec-num">03</span>
      <h2>Corpus-Wide Directional Grammar: Proclitics vs. Enclitics</h2>
    </div>
    <p class="sec-lead">
      Measuring conditional entropy asymmetry (<code>H_right &minus; H_left</code>) reveals a stable split between pre-restricted closers/enclitics
      and post-open openers/proclitics. This asymmetry replicates across unrelated tablet families (<strong>r = {repl_excl_i['pearson_r']:.2f}</strong>,
      <em>p</em> = {repl_excl_i['pearson_p']:.2e}, excluding Staff I; <strong>r = {repl['pearson_r']:.2f}</strong> including Staff).
    </p>
    {spectrum_svg}
    <div class="callout-warn">
      <strong>Important methodological caveat:</strong> The Rapa Nui function-word strip (<code>o</code>, <code>i</code>, <code>ki</code> vs. <code>he</code>, <code>te</code>)
      is shown strictly as a <strong>typological / structural analogy</strong> illustrating how Polynesian pre-nominal and clause-initial particles produce
      similar entropy asymmetries. It is <strong>NOT</strong> a phonetic equation between any Rongorongo sign and any Rapa Nui word.
    </div>
  </section>

  <!-- SECTION 4 -->
  <section id="sec-4">
    <div class="sec-head">
      <span class="sec-num">04</span>
      <h2>Annotated Real Passage: Mamari Lunar Sequence (Ca07 → Ca08) &amp; Honest Scoreboard</h2>
    </div>
    <p class="sec-lead">
      Restoring the line break between <code>Ca07</code> and <code>Ca08</code> on Tablet C (Mamari) recovers the continuous
      <strong><code>040 &times; 5</code></strong> crescent run immediately preceding the repeating lunar-calendar divider
      (<code>390 · 041 · 378 · 041 · 670 · 008 · 078 · 711</code>).
    </p>
    {mamari_svg}

    <div class="two-col" style="margin-top: 20px;">
      <div class="score-col established">
        <h3 class="badge-core">Established Structural Facts</h3>
        <ul>
          <li><strong>Frequency-based Core/Tail grouping:</strong> 52 Core signs cover 86.0% of tokens; 129 Tail signs are +18.1% larger, more standalone, and ~2&times; more tablet-localized.</li>
          <li><strong>Replicating directional asymmetry:</strong> Entropy asymmetry (<code>H_right &minus; H_left</code>) correlates at <em>r</em> = 0.71 across unrelated tablets (excl. Staff).</li>
          <li><strong>Staff phrase framing:</strong> <code>h76</code> acts as a right-attaching frame separator; <code>h532</code> (+2.02 bits) opens frames and <code>h90</code> (&minus;1.14 bits) closes them.</li>
          <li><strong>Mamari calendar structure:</strong> <code>040</code> crescent runs (including the restored <code>Ca07→Ca08</code> 5-crescent run) alternate with a fixed 8-sign divider.</li>
        </ul>
      </div>
      <div class="score-col open">
        <h3 style="color: var(--red);">Not Yet Deciphered</h3>
        <ul>
          <li><strong>Zero confirmed phonetic values:</strong> No sign has a verified CV, CVC, or word reading.</li>
          <li><strong>Drawing bias:</strong> Barthel and Fischer paths record editorial decisions. Visual similarity cannot independently validate their readings. See the surface audit.</li>
          <li><strong>Zero confirmed translations:</strong> Structural roles (opener, closer, boundary, localized Tail sign) do not yield lexical meanings.</li>
          <li><strong>Unproven language mapping:</strong> Typological parallels with Rapa Nui particles are structural analogies, not proof of a 1:1 Rapa Nui encoding.</li>
          <li><strong>Ligature internal rules:</strong> How fused Core-sign compounds map to phonology vs. semantics remains open.</li>
        </ul>
      </div>
    </div>
  </section>

  <footer>
    Generated reproducibly by <code>rongorongo/discovery/build_hypothesis_html.py</code> from
    <code>atlas/local/atlas.sqlite</code> (read-only) and <code>discovery/results.json</code>.
  </footer>
</div>
</body>
</html>
"""

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(page_html, encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
