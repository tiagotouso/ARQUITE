import json
import math
import os
import sys
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Circle, Arc, Polygon


def subtract_intervals(base_start, base_end, cuts):
    segments = [(base_start, base_end)]
    for c1, c2 in sorted(cuts):
        new_segs = []
        for s1, s2 in segments:
            if c2 <= s1 + 1e-4 or c1 >= s2 - 1e-4:
                new_segs.append((s1, s2))
            else:
                if c1 > s1 + 1e-4:
                    new_segs.append((s1, round(c1, 4)))
                if c2 < s2 - 1e-4:
                    new_segs.append((round(c2, 4), s2))
        segments = new_segs
    return segments


def draw_shadow_rect(ax, x, y, w, h, dx=0.10, dy=-0.10, alpha=0.18, zorder=3):
    ax.add_patch(
        patches.Rectangle(
            (x + dx, y + dy),
            w,
            h,
            facecolor="#1A211E",
            edgecolor="none",
            alpha=alpha,
            zorder=zorder,
        )
    )


def generate_humanized_plan(spec_path, out_png):
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    lot_w = spec["lot"]["width"]
    lot_l = spec["lot"]["length"]

    fig, ax = plt.subplots(figsize=(13, 22), dpi=220)
    fig.patch.set_facecolor("#F4F1EA")
    ax.set_facecolor("#F4F1EA")

    # 1. Base Lawn Texture across the entire lot
    ax.add_patch(
        patches.Rectangle(
            (0, 0),
            lot_w,
            lot_l,
            facecolor="#78A860",
            edgecolor="none",
            zorder=1,
        )
    )
    # Subtle grass stripes for architectural presentation look
    for gy in np.arange(0.0, lot_l, 0.80):
        ax.add_patch(
            patches.Rectangle(
                (0.15, gy),
                lot_w - 0.30,
                0.40,
                facecolor="#82B368",
                edgecolor="none",
                alpha=0.45,
                zorder=1.1,
            )
        )

    # Flowerbeds along lot perimeter (dynamic to lot_w and lot_l)
    ax.add_patch(patches.Rectangle((0.15, 0.15), 0.45, lot_l - 0.30, facecolor="#5D8C47", alpha=0.5, zorder=1.2))
    ax.add_patch(patches.Rectangle((0.15, lot_l - 0.70), lot_w - 0.30, 0.55, facecolor="#5D8C47", alpha=0.5, zorder=1.2))

    # Right service corridor gravel/paving (only when house does not touch east wall and not explicitly grass)
    hb = spec["house_bounds"]
    if hb.get("x_max", lot_w) < lot_w - 0.30 and spec.get("right_corridor_floor") != "grama":
        ax.add_patch(
            patches.Rectangle(
                (hb["x_max"], hb["y_min"]),
                (lot_w - 0.15) - hb["x_max"],
                hb["y_max"] - hb["y_min"],
                facecolor="#D8D4CC",
                edgecolor="none",
                zorder=1.3,
            )
        )

    # 2. Room Floors with realistic architectural textures
    FLOOR_COLORS = {
        "porcelanato_bege": ("#EFEAE1", "#DFD8CC", 0.80),
        "porcelanato_claro": ("#F5F3EE", "#E2DDD5", 0.65),
        "ceramica_clara": ("#E8EEF0", "#D0DCE0", 0.50),
        "madeira_clara": ("#D4A77A", "#BC8F62", 0.22),
        "piso_garagem": ("#D6D3CD", "#BEB9B0", 0.60),
    }

    # Drop shadow under the whole house block
    hb = spec["house_bounds"]
    draw_shadow_rect(
        ax,
        hb["x_min"],
        hb["y_min"],
        hb["x_max"] - hb["x_min"],
        hb["y_max"] - hb["y_min"],
        dx=0.22,
        dy=-0.22,
        alpha=0.25,
        zorder=1.8,
    )

    for rm in spec.get("rooms", []):
        ftype = rm.get("floor_type", "porcelanato_bege")
        if ftype == "grama":
            continue
        x1, y1, x2, y2 = rm["x1"], rm["y1"], rm["x2"], rm["y2"]
        base_col, grid_col, step = FLOOR_COLORS.get(ftype, ("#EFEAE1", "#DFD8CC", 0.75))
        ax.add_patch(
            patches.Rectangle(
                (x1, y1),
                x2 - x1,
                y2 - y1,
                facecolor=base_col,
                edgecolor="none",
                zorder=2,
            )
        )
        if ftype == "madeira_clara":
            # Wood planks
            for py in np.arange(y1, y2, step):
                ax.plot([x1, x2], [py, py], color=grid_col, linewidth=0.7, alpha=0.7, zorder=2.1)
        else:
            # Tile grid
            for px in np.arange(x1, x2, step):
                ax.plot([px, px], [y1, y2], color=grid_col, linewidth=0.6, alpha=0.65, zorder=2.1)
            for py in np.arange(y1, y2, step):
                ax.plot([x1, x2], [py, py], color=grid_col, linewidth=0.6, alpha=0.65, zorder=2.1)

    # Stepping stones pathway ONLY in designated open corridors (never overlapping house or cars!)
    rooms_by_id = {r["id"]: r for r in spec.get("rooms", [])}
    if "jardim_lateral" in rooms_by_id and lot_l <= 20.5:
        for sy in [1.20, 2.00, 2.80, 3.60, 4.40, 5.40, 6.30, 7.20, 8.10, 9.00, 9.90, 10.80, 11.70, 12.60, 13.50, 14.40]:
            draw_shadow_rect(ax, 1.65, sy, 0.55, 0.45, dx=0.05, dy=-0.05, alpha=0.18, zorder=2.2)
            ax.add_patch(FancyBboxPatch((1.65, sy), 0.55, 0.45, boxstyle="round,pad=0.02,rounding_size=0.08", facecolor="#E6E1D6", edgecolor="#BFB8A8", linewidth=0.8, zorder=2.3))
        for sy in [0.50, 1.35, 2.20, 3.05, 3.90]:
            ax.add_patch(FancyBboxPatch((7.85, sy), 0.75, 0.55, boxstyle="round,pad=0.02,rounding_size=0.06", facecolor="#E6E1D6", edgecolor="#BFB8A8", linewidth=0.8, zorder=2.3))
    elif "corredor_acesso" in rooms_by_id:
        corr = rooms_by_id["corredor_acesso"]
        sy = corr["y1"] + 0.35
        while sy < corr["y2"] - 0.55:
            sx = corr["x1"] + 0.18
            sw = (corr["x2"] - corr["x1"]) - 0.36
            draw_shadow_rect(ax, sx, sy, sw, 0.48, dx=0.04, dy=-0.04, alpha=0.16, zorder=2.2)
            ax.add_patch(FancyBboxPatch((sx, sy), sw, 0.48, boxstyle="round,pad=0.02,rounding_size=0.06", facecolor="#E6E1D6", edgecolor="#BFB8A8", linewidth=0.8, zorder=2.3))
            sy += 0.72
        for sy_f in [0.45, 1.15, 1.85, 2.55]:
            draw_shadow_rect(ax, lot_w - 1.15, sy_f, 0.80, 0.48, dx=0.04, dy=-0.04, alpha=0.16, zorder=2.2)
            ax.add_patch(FancyBboxPatch((lot_w - 1.15, sy_f), 0.80, 0.48, boxstyle="round,pad=0.02,rounding_size=0.06", facecolor="#E6E1D6", edgecolor="#BFB8A8", linewidth=0.8, zorder=2.3))

    # 3. Garden & Relaxation Area Elements
    for g in spec.get("garden", []):
        gtype = g["type"]
        if gtype == "deck":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            draw_shadow_rect(ax, x1, y1, x2 - x1, y2 - y1, dx=0.14, dy=-0.14, alpha=0.22, zorder=2.4)
            ax.add_patch(
                patches.Rectangle(
                    (x1, y1),
                    x2 - x1,
                    y2 - y1,
                    facecolor="#B67B48",
                    edgecolor="#7D4E24",
                    linewidth=1.4,
                    zorder=2.5,
                )
            )
            for py in np.arange(y1 + 0.22, y2, 0.22):
                ax.plot([x1, x2], [py, py], color="#8C582B", linewidth=0.8, alpha=0.75, zorder=2.6)

        elif gtype == "pergola":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            # Overhead pergola wooden rafters with subtle shadow
            for px in np.arange(x1, x2 + 0.01, 0.36):
                ax.add_patch(
                    patches.Rectangle(
                        (px + 0.06, y1 - 0.06),
                        0.07,
                        y2 - y1,
                        facecolor="#1A1A1A",
                        alpha=0.14,
                        zorder=4.5,
                    )
                )
                ax.add_patch(
                    patches.Rectangle(
                        (px, y1),
                        0.07,
                        y2 - y1,
                        facecolor="#6D411D",
                        edgecolor="#4A2B11",
                        linewidth=0.5,
                        alpha=0.72,
                        zorder=4.6,
                    )
                )

        elif gtype == "ofuro":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
            r = min(x2 - x1, y2 - y1) / 2.0
            ax.add_patch(Circle((cx + 0.08, cy - 0.08), r, facecolor="#1A211E", alpha=0.22, zorder=2.65))
            ax.add_patch(Circle((cx, cy), r, facecolor="#EAE4D7", edgecolor="#7D4E24", linewidth=1.6, zorder=2.7))
            ax.add_patch(Circle((cx, cy), r * 0.86, facecolor="#36B6D8", edgecolor="#1B7F9E", linewidth=1.1, zorder=2.75))
            ax.add_patch(Circle((cx, cy), r * 0.56, facecolor="#68D4EE", edgecolor="#2898B8", linewidth=0.8, alpha=0.65, zorder=2.8))
            ax.text(
                cx,
                cy,
                "OFURÔ",
                ha="center",
                va="center",
                fontsize=7.2,
                fontweight="bold",
                color="#0F3542",
                bbox=dict(boxstyle="round,pad=0.18", facecolor="#FFFFFF", edgecolor="#58C7E5", alpha=0.82, linewidth=0.7),
                zorder=8,
            )

        elif gtype in ("pool", "pond"):
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            draw_shadow_rect(ax, x1, y1, x2 - x1, y2 - y1, dx=0.08, dy=-0.08, alpha=0.22, zorder=2.4)
            # Athermic stone border (Borda atermica)
            ax.add_patch(
                FancyBboxPatch(
                    (x1, y1),
                    x2 - x1,
                    y2 - y1,
                    boxstyle="round,pad=0.01,rounding_size=0.08",
                    facecolor="#EAE4D7",
                    edgecolor="#B5AC9A",
                    linewidth=1.4,
                    zorder=2.5,
                )
            )
            # Crystal clear swimming pool water
            ix1, iy1, ix2, iy2 = x1 + 0.14, y1 + 0.14, x2 - 0.14, y2 - 0.14
            ax.add_patch(
                FancyBboxPatch(
                    (ix1, iy1),
                    ix2 - ix1,
                    iy2 - iy1,
                    boxstyle="round,pad=0.01,rounding_size=0.05",
                    facecolor="#2FAED1",
                    edgecolor="#1B7F9E",
                    linewidth=1.1,
                    zorder=2.6,
                )
            )
            # Pool tile grid
            for px in np.arange(ix1 + 0.25, ix2, 0.25):
                ax.plot([px, px], [iy1, iy2], color="#58C7E5", linewidth=0.5, alpha=0.55, zorder=2.65)
            for py in np.arange(iy1 + 0.25, iy2, 0.25):
                ax.plot([ix1, ix2], [py, py], color="#58C7E5", linewidth=0.5, alpha=0.55, zorder=2.65)
            # Submerged entry steps (Prainha / Degraus)
            for idx, step_h in enumerate([0.66, 0.44, 0.22]):
                ax.add_patch(
                    patches.Rectangle(
                        (ix1, iy1),
                        ix2 - ix1,
                        step_h,
                        facecolor="#6AD2ED",
                        edgecolor="#218AA8",
                        linewidth=0.7,
                        alpha=0.45,
                        zorder=2.7 + idx * 0.05,
                    )
                )
            pool_area = (x2 - x1) * (y2 - y1)
            ax.text(
                (x1 + x2) / 2,
                (y1 + y2) / 2 + 0.25,
                f"PISCINA\n{pool_area:.1f} m²",
                ha="center",
                va="center",
                fontsize=7.2,
                fontweight="bold",
                color="#0F3542",
                bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFFFFF", edgecolor="#58C7E5", alpha=0.80, linewidth=0.7),
                zorder=8,
            )

        elif gtype in ("outdoor_sofa", "outdoor_chair", "outdoor_table", "lounger"):
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            draw_shadow_rect(ax, x1, y1, x2 - x1, y2 - y1, dx=0.08, dy=-0.08, alpha=0.22, zorder=3.1)
            col = "#EAE3D5" if gtype != "outdoor_table" else "#7A5230"
            ax.add_patch(
                FancyBboxPatch(
                    (x1, y1),
                    x2 - x1,
                    y2 - y1,
                    boxstyle="round,pad=0.01,rounding_size=0.06",
                    facecolor=col,
                    edgecolor="#5A4632",
                    linewidth=1.0,
                    zorder=3.2,
                )
            )
            if gtype == "outdoor_table":
                # Eco fireplace / centerpiece
                ax.add_patch(
                    Circle(
                        ((x1 + x2) / 2, (y1 + y2) / 2),
                        0.16,
                        facecolor="#F28C38",
                        edgecolor="#FCE38A",
                        linewidth=1.2,
                        zorder=3.4,
                    )
                )
            elif gtype == "lounger":
                ax.add_patch(
                    patches.Rectangle(
                        (x1 + 0.08, y2 - 0.45),
                        x2 - x1 - 0.16,
                        0.32,
                        facecolor="#D8CFC0",
                        edgecolor="#9E9382",
                        linewidth=0.7,
                        zorder=3.3,
                    )
                )

        elif gtype == "car":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            draw_shadow_rect(ax, x1, y1, x2 - x1, y2 - y1, dx=0.14, dy=-0.14, alpha=0.24, zorder=3.0)
            ax.add_patch(
                FancyBboxPatch(
                    (x1, y1),
                    x2 - x1,
                    y2 - y1,
                    boxstyle="round,pad=0.02,rounding_size=0.28",
                    facecolor="#3B4D5E",
                    edgecolor="#1F2A36",
                    linewidth=1.4,
                    zorder=3.1,
                )
            )
            # Windshield & cabin roof
            ax.add_patch(
                FancyBboxPatch(
                    (x1 + 0.18, y1 + 0.90),
                    x2 - x1 - 0.36,
                    y2 - y1 - 1.55,
                    boxstyle="round,pad=0.01,rounding_size=0.15",
                    facecolor="#82A3B8",
                    edgecolor="#243342",
                    linewidth=1.0,
                    zorder=3.2,
                )
            )
            ax.add_patch(
                FancyBboxPatch(
                    (x1 + 0.24, y1 + 1.45),
                    x2 - x1 - 0.48,
                    y2 - y1 - 2.40,
                    boxstyle="round,pad=0.01,rounding_size=0.10",
                    facecolor="#4A6075",
                    edgecolor="#243342",
                    linewidth=0.8,
                    zorder=3.3,
                )
            )

        elif gtype == "tree":
            cx, cy, r = g["cx"], g["cy"], g["r"]
            ax.add_patch(Circle((cx + 0.14, cy - 0.14), r, facecolor="#1A211E", alpha=0.22, zorder=4.7))
            ax.add_patch(Circle((cx, cy), r, facecolor="#4C853B", edgecolor="#2E5722", linewidth=1.2, zorder=4.8))
            ax.add_patch(Circle((cx - 0.08, cy + 0.08), r * 0.72, facecolor="#63A34E", edgecolor="none", alpha=0.85, zorder=4.9))
            ax.add_patch(Circle((cx + 0.06, cy - 0.05), r * 0.42, facecolor="#82C268", edgecolor="none", alpha=0.85, zorder=5.0))
            if "Ipe" in g["name"]:
                for fx, fy in [(cx - 0.2, cy + 0.2), (cx + 0.22, cy + 0.1), (cx, cy - 0.25), (cx - 0.1, cy - 0.05)]:
                    ax.add_patch(Circle((fx, fy), 0.10, facecolor="#F5C842", edgecolor="none", alpha=0.9, zorder=5.1))

    # Add ornamental bushes ONLY in open garden zones (adapted to layout)
    if "jardim_lateral" in rooms_by_id and lot_l <= 20.5:
        bush_coords = [
            (0.45, 1.0, 0.28), (0.45, 3.8, 0.30), (3.80, 4.45, 0.26),
            (0.45, 5.8, 0.26), (0.45, 9.0, 0.30), (0.45, 10.6, 0.26), (0.45, 14.0, 0.30),
            (3.50, 19.35, 0.32), (5.50, 19.35, 0.28), (7.20, 19.35, 0.32)
        ]
    else:
        raw_bushes = [
            (6.05, 0.65, 0.28), (7.05, 0.65, 0.30), (8.00, 0.65, 0.26),
            (2.85, 17.65, 0.28), (4.65, 17.65, 0.28),
            (0.55, lot_l - 0.65, 0.30), (lot_w - 0.55, lot_l - 0.65, 0.30),
        ]
        # Filter out any decorative bush that falls inside an indoor room or deck/ofuro/pool
        blocked_rects = [
            (r["x1"] - 0.25, r["y1"] - 0.25, r["x2"] + 0.25, r["y2"] + 0.25)
            for r in spec.get("rooms", [])
            if r.get("is_indoor", True)
        ] + [
            (g["x1"] - 0.20, g["y1"] - 0.20, g["x2"] + 0.20, g["y2"] + 0.20)
            for g in spec.get("garden", [])
            if g["type"] in ("deck", "ofuro", "pool", "car")
        ]
        bush_coords = [
            (bx, by, br)
            for (bx, by, br) in raw_bushes
            if not any(x1 <= bx <= x2 and y1 <= by <= y2 for (x1, y1, x2, y2) in blocked_rects)
        ]
    for bx, by, br in bush_coords:
        ax.add_patch(Circle((bx + 0.06, by - 0.06), br, facecolor="#1A211E", alpha=0.18, zorder=4.6))
        ax.add_patch(Circle((bx, by), br, facecolor="#569443", edgecolor="#366328", linewidth=0.9, zorder=4.7))
        ax.add_patch(Circle((bx - 0.04, by + 0.04), br * 0.6, facecolor="#78B863", edgecolor="none", zorder=4.8))

    # 4. Indoor Furniture with rich details and drop shadows
    for item in spec.get("furniture", []):
        x1, y1, x2, y2 = item["x1"], item["y1"], item["x2"], item["y2"]
        w, h = x2 - x1, y2 - y1
        ftype = item["type"]
        facing = item.get("facing", "+x")

        if ftype == "rug":
            ax.add_patch(
                FancyBboxPatch(
                    (x1, y1),
                    w,
                    h,
                    boxstyle="round,pad=0.01,rounding_size=0.05",
                    facecolor="#D5CBBF",
                    edgecolor="#B5A898",
                    linewidth=1.0,
                    alpha=0.85,
                    zorder=2.4,
                )
            )
            ax.add_patch(
                patches.Rectangle(
                    (x1 + 0.10, y1 + 0.10),
                    w - 0.20,
                    h - 0.20,
                    facecolor="none",
                    edgecolor="#9E8F7C",
                    linewidth=0.8,
                    linestyle="--",
                    zorder=2.5,
                )
            )
            continue

        draw_shadow_rect(ax, x1, y1, w, h, dx=0.07, dy=-0.07, alpha=0.20, zorder=3.0)

        if ftype in ("double_bed", "single_bed"):
            # Mattress
            ax.add_patch(
                FancyBboxPatch(
                    (x1, y1),
                    w,
                    h,
                    boxstyle="round,pad=0.01,rounding_size=0.06",
                    facecolor="#F7F5F0",
                    edgecolor="#8C7A6B",
                    linewidth=1.1,
                    zorder=3.2,
                )
            )
            if facing == "-x":
                # Blanket on left side, pillows on right (against East wall)
                ax.add_patch(
                    FancyBboxPatch(
                        (x1 + 0.04, y1 + 0.04),
                        w * 0.62,
                        h - 0.08,
                        boxstyle="round,pad=0.01,rounding_size=0.05",
                        facecolor="#6C8C9E",
                        edgecolor="#4A6675",
                        linewidth=0.9,
                        zorder=3.3,
                    )
                )
                ax.add_patch(patches.Rectangle((x2 - 0.08, y1), 0.08, h, facecolor="#6E4E32", edgecolor="#4A321D", zorder=3.4))
                if ftype == "double_bed":
                    ax.add_patch(FancyBboxPatch((x2 - 0.42, y1 + 0.14), 0.28, h / 2 - 0.20, boxstyle="round,pad=0.01,rounding_size=0.05", facecolor="#FFFFFF", edgecolor="#B0A89E", zorder=3.4))
                    ax.add_patch(FancyBboxPatch((x2 - 0.42, (y1 + y2) / 2 + 0.06), 0.28, h / 2 - 0.20, boxstyle="round,pad=0.01,rounding_size=0.05", facecolor="#FFFFFF", edgecolor="#B0A89E", zorder=3.4))
            else:
                # Headboard on left (West wall)
                ax.add_patch(
                    FancyBboxPatch(
                        (x1 + w * 0.34, y1 + 0.04),
                        w * 0.62,
                        h - 0.08,
                        boxstyle="round,pad=0.01,rounding_size=0.05",
                        facecolor="#82A38C",
                        edgecolor="#56735F",
                        linewidth=0.9,
                        zorder=3.3,
                    )
                )
                ax.add_patch(patches.Rectangle((x1, y1), 0.08, h, facecolor="#6E4E32", edgecolor="#4A321D", zorder=3.4))
                ax.add_patch(FancyBboxPatch((x1 + 0.14, y1 + 0.18), 0.28, h - 0.36, boxstyle="round,pad=0.01,rounding_size=0.05", facecolor="#FFFFFF", edgecolor="#B0A89E", zorder=3.4))

        elif ftype == "sofa":
            ax.add_patch(
                FancyBboxPatch(
                    (x1, y1),
                    w,
                    h,
                    boxstyle="round,pad=0.01,rounding_size=0.07",
                    facecolor="#C9BBA8",
                    edgecolor="#7D6F5D",
                    linewidth=1.1,
                    zorder=3.2,
                )
            )
            # Backrest & armrests
            ax.add_patch(patches.Rectangle((x2 - 0.18, y1 + 0.03), 0.15, h - 0.06, facecolor="#B0A08C", edgecolor="#7D6F5D", linewidth=0.8, zorder=3.3))
            ax.add_patch(patches.Rectangle((x1 + 0.03, y1 + 0.03), w - 0.21, 0.15, facecolor="#B0A08C", edgecolor="#7D6F5D", linewidth=0.8, zorder=3.3))
            ax.add_patch(patches.Rectangle((x1 + 0.03, y2 - 0.18), w - 0.21, 0.15, facecolor="#B0A08C", edgecolor="#7D6F5D", linewidth=0.8, zorder=3.3))

        elif ftype == "dining_table":
            # 4 Chairs
            tx1, ty1, tx2, ty2 = x1 + 0.15, y1 + 0.14, x2 - 0.15, y2 - 0.14
            xm = (tx1 + tx2) / 2.0
            for cx1, cy1, cw, ch in [
                (tx1 + 0.10, ty2 - 0.02, 0.42, 0.16),
                (xm + 0.06, ty2 - 0.02, 0.42, 0.16),
                (tx1 + 0.10, y1, 0.42, 0.16),
                (xm + 0.06, y1, 0.42, 0.16),
            ]:
                ax.add_patch(FancyBboxPatch((cx1, cy1), cw, ch, boxstyle="round,pad=0.01,rounding_size=0.04", facecolor="#A8927B", edgecolor="#5E4B38", zorder=3.1))
            # Wooden table top
            ax.add_patch(
                FancyBboxPatch(
                    (tx1, ty1),
                    tx2 - tx1,
                    ty2 - ty1,
                    boxstyle="round,pad=0.01,rounding_size=0.06",
                    facecolor="#8F6139",
                    edgecolor="#54361C",
                    linewidth=1.1,
                    zorder=3.3,
                )
            )

        elif ftype in ("kitchen_sink", "counter", "vanity", "laundry_sink"):
            ax.add_patch(patches.Rectangle((x1, y1), w, h, facecolor="#DEDAD2", edgecolor="#8A8479", linewidth=1.0, zorder=3.2))
            if ftype in ("kitchen_sink", "vanity", "laundry_sink"):
                ym = (y1 + y2) / 2.0
                xm = (x1 + x2) / 2.0
                bw = min(w * 0.65, 0.42)
                bh = min(h * 0.55, 0.55)
                ax.add_patch(FancyBboxPatch((xm - bw / 2, ym - bh / 2), bw, bh, boxstyle="round,pad=0.01,rounding_size=0.04", facecolor="#FFFFFF", edgecolor="#7C8A94", linewidth=0.9, zorder=3.3))
                ax.add_patch(Circle((xm, ym), 0.035, facecolor="#7C8A94", zorder=3.4))

        elif ftype == "stove":
            ax.add_patch(patches.Rectangle((x1, y1), w, h, facecolor="#3A3D40", edgecolor="#1E2022", linewidth=1.0, zorder=3.2))
            for bx in (x1 + 0.17, x2 - 0.17):
                for by in (y1 + 0.17, y2 - 0.17):
                    ax.add_patch(Circle((bx, by), 0.075, facecolor="#222426", edgecolor="#C4512D", linewidth=1.0, zorder=3.3))

        elif ftype in ("fridge", "washer"):
            ax.add_patch(FancyBboxPatch((x1, y1), w, h, boxstyle="round,pad=0.01,rounding_size=0.04", facecolor="#E3E7EA", edgecolor="#7E8891", linewidth=1.1, zorder=3.2))
            if ftype == "washer":
                ax.add_patch(Circle(((x1 + x2) / 2, (y1 + y2) / 2), 0.18, facecolor="#B8C7D1", edgecolor="#5B6973", linewidth=0.9, zorder=3.3))

        elif ftype == "toilet":
            ax.add_patch(FancyBboxPatch((x1 + 0.03, y2 - 0.20), w - 0.06, 0.18, boxstyle="round,pad=0.01,rounding_size=0.03", facecolor="#FFFFFF", edgecolor="#8B969E", linewidth=0.9, zorder=3.3))
            ax.add_patch(FancyBboxPatch((x1 + 0.06, y1 + 0.04), w - 0.12, h - 0.24, boxstyle="round,pad=0.01,rounding_size=0.14", facecolor="#FFFFFF", edgecolor="#8B969E", linewidth=0.9, zorder=3.2))

        elif ftype == "shower":
            ax.add_patch(patches.Rectangle((x1, y1), w, h, facecolor="#D9E8ED", edgecolor="#6599A8", linewidth=1.1, alpha=0.65, zorder=3.1))
            ax.add_patch(Circle((x2 - 0.16, (y1 + y2) / 2), 0.06, facecolor="#8C99A3", edgecolor="#4F5A61", zorder=3.3))

        elif ftype in ("closet", "closet_open", "closet_module"):
            # Open closet top view with internal module dividers and hanging bar
            ax.add_patch(
                FancyBboxPatch(
                    (x1, y1),
                    w,
                    h,
                    boxstyle="round,pad=0.01,rounding_size=0.02",
                    facecolor="#E3DACD",
                    edgecolor="#7A6A58",
                    linewidth=1.0,
                    zorder=3.2,
                )
            )
            if w >= h:
                n_mods = max(2, min(6, int(round(w / 0.65))))
                for i in range(1, n_mods):
                    dx = x1 + i * w / n_mods
                    ax.plot([dx, dx], [y1, y2], color="#7A6A58", linewidth=0.9, zorder=3.3)
                ax.plot([x1 + 0.04, x2 - 0.04], [(y1 + y2) / 2, (y1 + y2) / 2], color="#9AA3AB", linewidth=1.2, linestyle="--", zorder=3.35)
            else:
                n_mods = max(2, min(6, int(round(h / 0.65))))
                for i in range(1, n_mods):
                    dy = y1 + i * h / n_mods
                    ax.plot([x1, x2], [dy, dy], color="#7A6A58", linewidth=0.9, zorder=3.3)
                ax.plot([(x1 + x2) / 2, (x1 + x2) / 2], [y1 + 0.04, y2 - 0.04], color="#9AA3AB", linewidth=1.2, linestyle="--", zorder=3.35)

        elif ftype == "wardrobe":
            # Wardrobe with individual door divisions & front leaf line
            ax.add_patch(
                FancyBboxPatch(
                    (x1, y1),
                    w,
                    h,
                    boxstyle="round,pad=0.01,rounding_size=0.03",
                    facecolor="#A87E56",
                    edgecolor="#593B1F",
                    linewidth=1.0,
                    zorder=3.2,
                )
            )
            if w >= h:
                n_doors = max(2, min(6, int(round(w / 0.55))))
                for i in range(1, n_doors):
                    dx = x1 + i * w / n_doors
                    ax.plot([dx, dx], [y1, y2], color="#593B1F", linewidth=0.8, zorder=3.3)
                fy = (y2 - 0.05) if facing == "+y" else (y1 + 0.05)
                ax.plot([x1, x2], [fy, fy], color="#593B1F", linewidth=0.9, zorder=3.35)
            else:
                n_doors = max(2, min(6, int(round(h / 0.55))))
                for i in range(1, n_doors):
                    dy = y1 + i * h / n_doors
                    ax.plot([x1, x2], [dy, dy], color="#593B1F", linewidth=0.8, zorder=3.3)
                fx = (x2 - 0.05) if facing == "+x" else (x1 + 0.05)
                ax.plot([fx, fx], [y1, y2], color="#593B1F", linewidth=0.9, zorder=3.35)

        else:
            # Nightstands, desks, TV stand, coffee table
            ax.add_patch(
                FancyBboxPatch(
                    (x1, y1),
                    w,
                    h,
                    boxstyle="round,pad=0.01,rounding_size=0.03",
                    facecolor="#9E7148",
                    edgecolor="#593B1F",
                    linewidth=1.0,
                    zorder=3.2,
                )
            )
            if ftype == "tv_stand":
                ax.add_patch(patches.Rectangle((x1 + 0.08, y1 + 0.15), 0.06, h - 0.30, facecolor="#1F2429", zorder=3.4))

    # 5. Walls, Windows, and Doors (Top Architecture Layer)
    walls_h = {w["id"]: w for w in spec.get("walls_h", [])}
    walls_v = {w["id"]: w for w in spec.get("walls_v", [])}

    cuts_h = {wid: [] for wid in walls_h}
    cuts_v = {wid: [] for wid in walls_v}
    for kind in ("doors", "windows", "openings"):
        for o in spec.get(kind, []):
            p1, p2 = o["pos"], round(o["pos"] + o["width"], 4)
            if o["wall_type"] == "h":
                cuts_h[o["wall_id"]].append((p1, p2))
                wh = walls_h[o["wall_id"]]
                for wvid, wv in walls_v.items():
                    if wv["x"] + wv["t"] > p1 + 1e-4 and wv["x"] < p2 - 1e-4:
                        cuts_v[wvid].append((wh["y"] - 0.02, round(wh["y"] + wh["t"] + 0.02, 4)))
            else:
                cuts_v[o["wall_id"]].append((p1, p2))
                wv = walls_v[o["wall_id"]]
                for whid, wh in walls_h.items():
                    if wh["y"] + wh["t"] > p1 + 1e-4 and wh["y"] < p2 - 1e-4:
                        cuts_h[whid].append((wv["x"] - 0.02, round(wv["x"] + wv["t"] + 0.02, 4)))

    is_eco_brick = spec.get("wall_material") == "tijolo_ecologico"
    for wid, wh in walls_h.items():
        y1, t = wh["y"], wh["t"]
        if is_eco_brick:
            col = "#8A4F35" if wh.get("is_perimeter") else "#A65332"
            ecol = "#522817"
        else:
            col = "#4A4845" if wh.get("is_perimeter") else "#262523"
            ecol = "#111111"
        for sx1, sx2 in subtract_intervals(wh["x1"], wh["x2"], cuts_h[wid]):
            draw_shadow_rect(ax, sx1, y1, sx2 - sx1, t, dx=0.06, dy=-0.06, alpha=0.22, zorder=5.5)
            ax.add_patch(patches.Rectangle((sx1, y1), sx2 - sx1, t, facecolor=col, edgecolor=ecol, linewidth=0.8, zorder=6))

    for wid, wv in walls_v.items():
        x1, t = wv["x"], wv["t"]
        if is_eco_brick:
            col = "#8A4F35" if wv.get("is_perimeter") else "#A65332"
            ecol = "#522817"
        else:
            col = "#4A4845" if wv.get("is_perimeter") else "#262523"
            ecol = "#111111"
        for sy1, sy2 in subtract_intervals(wv["y1"], wv["y2"], cuts_v[wid]):
            draw_shadow_rect(ax, x1, sy1, t, sy2 - sy1, dx=0.06, dy=-0.06, alpha=0.22, zorder=5.5)
            ax.add_patch(patches.Rectangle((x1, sy1), t, sy2 - sy1, facecolor=col, edgecolor=ecol, linewidth=0.8, zorder=6))

    # Windows
    for win in spec.get("windows", []):
        if win["wall_type"] == "h":
            wh = walls_h[win["wall_id"]]
            ax.add_patch(patches.Rectangle((win["pos"], wh["y"]), win["width"], wh["t"], facecolor="#99D9EA", edgecolor="#236E82", linewidth=1.0, zorder=6.2))
            ax.plot([win["pos"], win["pos"] + win["width"]], [wh["y"] + wh["t"] / 2, wh["y"] + wh["t"] / 2], color="#236E82", linewidth=1.0, zorder=6.3)
        else:
            wv = walls_v[win["wall_id"]]
            ax.add_patch(patches.Rectangle((wv["x"], win["pos"]), wv["t"], win["width"], facecolor="#99D9EA", edgecolor="#236E82", linewidth=1.0, zorder=6.2))
            ax.plot([wv["x"] + wv["t"] / 2, wv["x"] + wv["t"] / 2], [win["pos"], win["pos"] + win["width"]], color="#236E82", linewidth=1.0, zorder=6.3)

    # Doors, stone thresholds and swing arcs
    for op in spec.get("openings", []):
        if not op.get("has_threshold", True):
            continue
        if op["wall_type"] == "h":
            wh = walls_h[op["wall_id"]]
            ax.add_patch(patches.Rectangle((op["pos"], wh["y"]), op["width"], wh["t"], facecolor="#D6D1C7", edgecolor="#8F897E", linewidth=0.7, zorder=5.8))
        else:
            wv = walls_v[op["wall_id"]]
            ax.add_patch(patches.Rectangle((wv["x"], op["pos"]), wv["t"], op["width"], facecolor="#D6D1C7", edgecolor="#8F897E", linewidth=0.7, zorder=5.8))

    for d in spec.get("doors", []):
        r = d["width"]
        has_threshold = d.get("has_threshold", True)
        if d["wall_type"] == "h":
            wh = walls_h[d["wall_id"]]
            if has_threshold:
                ax.add_patch(patches.Rectangle((d["pos"], wh["y"]), r, wh["t"], facecolor="#CFC9BE", edgecolor="#857E73", linewidth=0.8, zorder=5.9))
            hy = wh["y"] + wh["t"] if d["swing"] == "+y" else wh["y"]
            hx = d["pos"] if d["hinge"] == "left" else d["pos"] + r
            dy = r if d["swing"] == "+y" else -r
            ax.plot([hx, hx], [hy, hy + dy], color="#7A4924", linewidth=2.6, zorder=6.4)
            if d["hinge"] == "left" and d["swing"] == "+y":
                t1, t2 = 0, 90
            elif d["hinge"] == "right" and d["swing"] == "+y":
                t1, t2 = 90, 180
            elif d["hinge"] == "left" and d["swing"] == "-y":
                t1, t2 = 270, 360
            else:
                t1, t2 = 180, 270
            ax.add_patch(Arc((hx, hy), 2 * r, 2 * r, theta1=t1, theta2=t2, color="#7A4924", linestyle="--", linewidth=1.0, zorder=6.3))
        else:
            wv = walls_v[d["wall_id"]]
            if has_threshold:
                ax.add_patch(patches.Rectangle((wv["x"], d["pos"]), wv["t"], r, facecolor="#CFC9BE", edgecolor="#857E73", linewidth=0.8, zorder=5.9))
            hx = wv["x"] + wv["t"] if d["swing"] == "+x" else wv["x"]
            hy = d["pos"] if d["hinge"] == "bottom" else d["pos"] + r
            dx = r if d["swing"] == "+x" else -r
            ax.plot([hx, hx + dx], [hy, hy], color="#7A4924", linewidth=2.6, zorder=6.4)
            if d["hinge"] == "bottom" and d["swing"] == "+x":
                t1, t2 = 0, 90
            elif d["hinge"] == "top" and d["swing"] == "+x":
                t1, t2 = 270, 360
            elif d["hinge"] == "bottom" and d["swing"] == "-x":
                t1, t2 = 90, 180
            else:
                t1, t2 = 180, 270
            ax.add_patch(Arc((hx, hy), 2 * r, 2 * r, theta1=t1, theta2=t2, color="#7A4924", linestyle="--", linewidth=1.0, zorder=6.3))

    # 6. Elegant Room Labels with Translucent Badges + Water Tank & Solar PV Roof Projection
    wt = spec.get("water_tank")
    if wt:
        ax.add_patch(
            Circle(
                (wt["cx"], wt["cy"]),
                wt["radius"],
                facecolor="#29B6F6",
                edgecolor="#01579B",
                linewidth=1.2,
                linestyle="--",
                alpha=0.22,
                zorder=6.6,
            )
        )
        ax.text(
            wt["cx"],
            wt["cy"] - wt["radius"] - 0.18,
            f"CX. D'ÁGUA {wt.get('capacity_liters', 1500)}L (PROJEÇÃO)",
            ha="center",
            va="top",
            fontsize=5.8,
            fontweight="bold",
            color="#01579B",
            bbox=dict(boxstyle="round,pad=0.14", facecolor="#E1F5FE", edgecolor="#0288D1", alpha=0.80, linewidth=0.6),
            zorder=8.2,
        )

    for rm in spec.get("rooms", []):
        rx, ry = rm.get("furn_label_pos", rm["label_pos"])
        w = rm["x2"] - rm["x1"]
        h = rm["y2"] - rm["y1"]
        area = w * h
        label_txt = f"{rm['name']}\n{area:.1f} m²"
        fsize = 7.0 if area < 5.5 else 8.2
        ax.text(
            rx,
            ry,
            label_txt,
            ha="center",
            va="center",
            fontsize=fsize,
            fontweight="bold",
            color="#1F2421",
            bbox=dict(boxstyle="round,pad=0.28", facecolor="#FFFFFF", edgecolor="#B8B2A6", alpha=0.82, linewidth=0.8),
            zorder=8,
        )

    # 7. Title Block, North Arrow & Scale Bar
    ax.set_xlim(-1.2, lot_w + 1.2)
    ax.set_ylim(-2.4, lot_l + 1.8)
    ax.set_aspect("equal")
    ax.axis("off")

    # Top Title Banner (100% dynamic from project_spec.json)
    lot_area = lot_w * lot_l
    indoor_area = sum((r["x2"] - r["x1"]) * (r["y2"] - r["y1"]) for r in spec.get("rooms", []) if r.get("is_indoor", True))
    free_area = max(0.0, lot_area - indoor_area)
    free_pct = (free_area / max(lot_area, 0.1)) * 100.0
    proj_title = spec.get("project_name", "PROJETO ARQUITETONICO RESIDENCIAL").upper()
    if len(proj_title) > 58:
        proj_title = proj_title[:55] + "..."

    ax.text(
        lot_w / 2,
        lot_l + 1.15,
        f"PLANTA BAIXA HUMANIZADA — {proj_title}",
        ha="center",
        va="center",
        fontsize=12.5,
        fontweight="bold",
        color="#1E2B22",
    )
    ax.text(
        lot_w / 2,
        lot_l + 0.55,
        f"Terreno: {lot_w:.2f} x {lot_l:.2f} m ({lot_area:.1f} m²)  |  Área Interna: {indoor_area:.1f} m²  |  Área Livre/Lazer/Garagem: {free_area:.1f} m² ({free_pct:.1f}%)",
        ha="center",
        va="center",
        fontsize=9.6,
        color="#3D4F42",
    )

    # Bottom Scale Bar & North Arrow
    ax.plot([0.5, 5.5], [-1.1, -1.1], color="#262523", linewidth=2.5)
    for sx in range(0, 6):
        ax.plot([0.5 + sx, 0.5 + sx], [-1.22, -0.98], color="#262523", linewidth=1.8)
        ax.text(0.5 + sx, -1.50, f"{sx}m", ha="center", va="center", fontsize=8.5, color="#262523")
    ax.text(3.0, -0.75, "ESCALA GRÁFICA (METROS)", ha="center", va="center", fontsize=8.5, fontweight="bold", color="#262523")

    # North Arrow
    nx, ny = 8.8, -1.15
    ax.add_patch(Circle((nx, ny), 0.45, facecolor="#FFFFFF", edgecolor="#262523", linewidth=1.2))
    ax.add_patch(Polygon([[nx, ny + 0.38], [nx - 0.16, ny - 0.22], [nx, ny - 0.08]], closed=True, facecolor="#262523"))
    ax.add_patch(Polygon([[nx, ny + 0.38], [nx + 0.16, ny - 0.22], [nx, ny - 0.08]], closed=True, facecolor="#A39E93"))
    ax.text(nx, ny + 0.62, "N", ha="center", va="center", fontsize=11, fontweight="bold", color="#262523")

    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    plt.tight_layout()
    plt.savefig(out_png, dpi=220, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print("[OK] Gerada Planta Humanizada:", out_png)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python generate_humanized_plan.py <project_spec.json> <out_png>")
        sys.exit(1)
    generate_humanized_plan(sys.argv[1], sys.argv[2])
