import json
import math
import os
import subprocess
import sys

CLI_PATH = r"C:\Program Files\CADCraft\cadcraft-cli.exe"


def subtract_intervals(base_start, base_end, cuts):
    """Subtract a list of (c_start, c_end) intervals from [base_start, base_end]."""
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


def build_base_cmds(spec):
    cmds = []
    cmds.append(("units", {"lunits": 2, "luprec": 2, "insunits": 6}))
    cmds.append(("layer.new", {"name": "A-WALL", "color": "White", "lineweight": 0.35, "current": True}))
    cmds.append(("layer.new", {"name": "A-DOOR", "color": "Green", "lineweight": 0.18}))
    cmds.append(("layer.new", {"name": "A-GLAZ", "color": "Cyan", "lineweight": 0.18}))
    cmds.append(("layer.new", {"name": "A-DETL", "color": "8", "lineweight": 0.13}))
    cmds.append(("layer.new", {"name": "A-TEXT", "color": "Yellow", "lineweight": 0.18}))
    cmds.append(("layer.new", {"name": "A-DIMS", "color": "30", "lineweight": 0.15}))
    cmds.append(("layer.new", {"name": "A-FURN", "color": "40", "lineweight": 0.15}))
    cmds.append(("layer.new", {"name": "A-LAND", "color": "82", "lineweight": 0.15}))

    walls_h = {w["id"]: w for w in spec.get("walls_h", [])}
    walls_v = {w["id"]: w for w in spec.get("walls_v", [])}

    # Collect openings per wall + auto-trim perpendicular walls that accidentally touch/cross an opening
    cuts_h = {wid: [] for wid in walls_h}
    cuts_v = {wid: [] for wid in walls_v}

    for d in spec.get("doors", []):
        p1, p2 = d["pos"], round(d["pos"] + d["width"], 4)
        if d["wall_type"] == "h":
            cuts_h[d["wall_id"]].append((p1, p2))
            wh = walls_h[d["wall_id"]]
            for wvid, wv in walls_v.items():
                if wv["x"] + wv["t"] > p1 + 1e-4 and wv["x"] < p2 - 1e-4:
                    cuts_v[wvid].append((wh["y"] - 0.02, round(wh["y"] + wh["t"] + 0.02, 4)))
        else:
            cuts_v[d["wall_id"]].append((p1, p2))
            wv = walls_v[d["wall_id"]]
            for whid, wh in walls_h.items():
                if wh["y"] + wh["t"] > p1 + 1e-4 and wh["y"] < p2 - 1e-4:
                    cuts_h[whid].append((wv["x"] - 0.02, round(wv["x"] + wv["t"] + 0.02, 4)))

    for w in spec.get("windows", []):
        p1, p2 = w["pos"], round(w["pos"] + w["width"], 4)
        if w["wall_type"] == "h":
            cuts_h[w["wall_id"]].append((p1, p2))
            wh = walls_h[w["wall_id"]]
            for wvid, wv in walls_v.items():
                if wv["x"] + wv["t"] > p1 + 1e-4 and wv["x"] < p2 - 1e-4:
                    cuts_v[wvid].append((wh["y"] - 0.02, round(wh["y"] + wh["t"] + 0.02, 4)))
        else:
            cuts_v[w["wall_id"]].append((p1, p2))
            wv = walls_v[w["wall_id"]]
            for whid, wh in walls_h.items():
                if wh["y"] + wh["t"] > p1 + 1e-4 and wh["y"] < p2 - 1e-4:
                    cuts_h[whid].append((wv["x"] - 0.02, round(wv["x"] + wv["t"] + 0.02, 4)))

    for op in spec.get("openings", []):
        p1, p2 = op["pos"], round(op["pos"] + op["width"], 4)
        if op["wall_type"] == "h":
            cuts_h[op["wall_id"]].append((p1, p2))
            wh = walls_h[op["wall_id"]]
            for wvid, wv in walls_v.items():
                if wv["x"] + wv["t"] > p1 + 1e-4 and wv["x"] < p2 - 1e-4:
                    cuts_v[wvid].append((wh["y"] - 0.02, round(wh["y"] + wh["t"] + 0.02, 4)))
        else:
            cuts_v[op["wall_id"]].append((p1, p2))
            wv = walls_v[op["wall_id"]]
            for whid, wh in walls_h.items():
                if wh["y"] + wh["t"] > p1 + 1e-4 and wh["y"] < p2 - 1e-4:
                    cuts_h[whid].append((wv["x"] - 0.02, round(wv["x"] + wv["t"] + 0.02, 4)))

    # Draw walls with openings cleanly cut
    cmds.append(("layer.current", {"name": "A-WALL"}))
    for wid, wh in walls_h.items():
        y1, y2 = wh["y"], round(wh["y"] + wh["t"], 4)
        segs = subtract_intervals(wh["x1"], wh["x2"], cuts_h[wid])
        for sx1, sx2 in segs:
            cmds.append(("line", {"points": [[sx1, y1], [sx2, y1], [sx2, y2], [sx1, y2], [sx1, y1]]}))

    for wid, wv in walls_v.items():
        x1, x2 = wv["x"], round(wv["x"] + wv["t"], 4)
        segs = subtract_intervals(wv["y1"], wv["y2"], cuts_v[wid])
        for sy1, sy2 in segs:
            cmds.append(("line", {"points": [[x1, sy1], [x2, sy1], [x2, sy2], [x1, sy2], [x1, sy1]]}))

    # Draw windows on A-GLAZ
    cmds.append(("layer.current", {"name": "A-GLAZ"}))
    for win in spec.get("windows", []):
        if win["wall_type"] == "h":
            wh = walls_h[win["wall_id"]]
            x1, x2 = win["pos"], round(win["pos"] + win["width"], 4)
            y_lo, y_hi = wh["y"], round(wh["y"] + wh["t"], 4)
            ym1 = round(y_lo + wh["t"] * 0.30, 4)
            ym2 = round(y_lo + wh["t"] * 0.70, 4)
            ym_mid = round((y_lo + y_hi) / 2.0, 4)
            cmds.append(("line", {"points": [[x1, y_lo], [x2, y_lo]]}))
            cmds.append(("line", {"points": [[x1, y_hi], [x2, y_hi]]}))
            cmds.append(("line", {"points": [[x1, ym1], [x2, ym1]]}))
            cmds.append(("line", {"points": [[x1, ym2], [x2, ym2]]}))
            if win.get("sliding", True):
                xm = round((x1 + x2) / 2.0, 4)
                cmds.append(("line", {"points": [[xm, ym1], [xm, ym2]]}))
                cmds.append(("line", {"points": [[round(x1 + 0.05, 4), ym_mid], [xm, ym_mid]]}))
        else:
            wv = walls_v[win["wall_id"]]
            y1, y2 = win["pos"], round(win["pos"] + win["width"], 4)
            x_lo, x_hi = wv["x"], round(wv["x"] + wv["t"], 4)
            xm1 = round(x_lo + wv["t"] * 0.30, 4)
            xm2 = round(x_lo + wv["t"] * 0.70, 4)
            xm_mid = round((x_lo + x_hi) / 2.0, 4)
            cmds.append(("line", {"points": [[x_lo, y1], [x_lo, y2]]}))
            cmds.append(("line", {"points": [[x_hi, y1], [x_hi, y2]]}))
            cmds.append(("line", {"points": [[xm1, y1], [xm1, y2]]}))
            cmds.append(("line", {"points": [[xm2, y1], [xm2, y2]]}))
            if win.get("sliding", True):
                ym = round((y1 + y2) / 2.0, 4)
                cmds.append(("line", {"points": [[xm1, ym], [xm2, ym]]}))
                cmds.append(("line", {"points": [[xm_mid, round(y1 + 0.05, 4)], [xm_mid, ym]]}))

    # Draw doors on A-DOOR
    cmds.append(("layer.current", {"name": "A-DOOR"}))
    t_leaf = 0.045
    for d in spec.get("doors", []):
        r = d["width"]
        if d["wall_type"] == "h":
            wh = walls_h[d["wall_id"]]
            x_left = d["pos"]
            x_right = round(d["pos"] + r, 4)
            hy = round(wh["y"] + wh["t"], 4) if d["swing"] == "+y" else wh["y"]
            hx = x_left if d["hinge"] == "left" else x_right
            dy = r if d["swing"] == "+y" else -r
            dx_t = t_leaf if d["hinge"] == "left" else -t_leaf
            # Door leaf open perpendicular to wall
            cmds.append((
                "line",
                {
                    "points": [
                        [hx, hy],
                        [round(hx + dx_t, 4), hy],
                        [round(hx + dx_t, 4), round(hy + dy, 4)],
                        [hx, round(hy + dy, 4)],
                        [hx, hy],
                    ]
                },
            ))
            # Arc from closed position to open position
            if d["hinge"] == "left" and d["swing"] == "+y":
                a1, a2 = 0.0, 90.0
            elif d["hinge"] == "right" and d["swing"] == "+y":
                a1, a2 = 90.0, 180.0
            elif d["hinge"] == "left" and d["swing"] == "-y":
                a1, a2 = 270.0, 360.0
            else:
                a1, a2 = 180.0, 270.0
            cmds.append(("arc", {"center": [hx, hy], "radius": r, "start": a1, "end": a2}))
        else:
            wv = walls_v[d["wall_id"]]
            y_bot = d["pos"]
            y_top = round(d["pos"] + r, 4)
            hx = round(wv["x"] + wv["t"], 4) if d["swing"] == "+x" else wv["x"]
            hy = y_bot if d["hinge"] == "bottom" else y_top
            dx = r if d["swing"] == "+x" else -r
            dy_t = t_leaf if d["hinge"] == "bottom" else -t_leaf
            cmds.append((
                "line",
                {
                    "points": [
                        [hx, hy],
                        [hx, round(hy + dy_t, 4)],
                        [round(hx + dx, 4), round(hy + dy_t, 4)],
                        [round(hx + dx, 4), hy],
                        [hx, hy],
                    ]
                },
            ))
            if d["hinge"] == "bottom" and d["swing"] == "+x":
                a1, a2 = 0.0, 90.0
            elif d["hinge"] == "top" and d["swing"] == "+x":
                a1, a2 = 270.0, 360.0
            elif d["hinge"] == "bottom" and d["swing"] == "-x":
                a1, a2 = 90.0, 180.0
            else:
                a1, a2 = 180.0, 270.0
            cmds.append(("arc", {"center": [hx, hy], "radius": r, "start": a1, "end": a2}))

    # Details on A-DETL (threshold lines for doors & openings)
    cmds.append(("layer.current", {"name": "A-DETL"}))
    for d in spec.get("doors", []):
        if not d.get("has_threshold", True):
            continue
        if d["wall_type"] == "h":
            wh = walls_h[d["wall_id"]]
            cmds.append(("line", {"points": [[d["pos"], wh["y"]], [round(d["pos"] + d["width"], 4), wh["y"]]]}))
            cmds.append(("line", {"points": [[d["pos"], round(wh["y"] + wh["t"], 4)], [round(d["pos"] + d["width"], 4), round(wh["y"] + wh["t"], 4)]]}))
        else:
            wv = walls_v[d["wall_id"]]
            cmds.append(("line", {"points": [[wv["x"], d["pos"]], [wv["x"], round(d["pos"] + d["width"], 4)]]}))
            cmds.append(("line", {"points": [[round(wv["x"] + wv["t"], 4), d["pos"]], [round(wv["x"] + wv["t"], 4), round(d["pos"] + d["width"], 4)]]}))

    for op in spec.get("openings", []):
        if op["wall_type"] == "h":
            wh = walls_h[op["wall_id"]]
            cmds.append(("line", {"points": [[op["pos"], wh["y"]], [round(op["pos"] + op["width"], 4), wh["y"]]]}))
            cmds.append(("line", {"points": [[op["pos"], round(wh["y"] + wh["t"], 4)], [round(op["pos"] + op["width"], 4), round(wh["y"] + wh["t"], 4)]]}))
        else:
            wv = walls_v[op["wall_id"]]
            cmds.append(("line", {"points": [[wv["x"], op["pos"]], [wv["x"], round(op["pos"] + op["width"], 4)]]}))
            cmds.append(("line", {"points": [[round(wv["x"] + wv["t"], 4), op["pos"]], [round(wv["x"] + wv["t"], 4), round(op["pos"] + op["width"], 4)]]}))

    #Projecao da Caixa d'Agua + Barrilete e Alcapao em A-DETL (quando presente no project_spec.json)
    wt = spec.get("water_tank")
    if wt:
        cmds.append(("circle", {"center": [wt["cx"], wt["cy"]], "radius": wt["radius"]}))
        cmds.append(("circle", {"center": [wt["cx"], wt["cy"]], "radius": round(wt["radius"] * 0.88, 4)}))
        ht = wt.get("access_hatch")
        if ht:
            cmds.append(("line", {"points": rect_pts(ht["x1"], ht["y1"], ht["x2"], ht["y2"])}))

    return cmds


def build_anno_cmds(spec, furnished=False):
    cmds = []
    cmds.append((
        "dimstyle",
        {
            "name": "METROS",
            "current": True,
            "textHeight": 0.20,
            "arrowSize": 0.14,
            "decimals": 2,
            "post": " m",
            "extOffset": 0.10,
            "extExtend": 0.12,
            "textGap": 0.08,
            "baselineSpacing": 0.45,
        },
    ))

    cmds.append(("layer.current", {"name": "A-TEXT"}))
    for rm in spec.get("rooms", []):
        rx, ry = rm.get("furn_label_pos", rm["label_pos"]) if furnished else rm["label_pos"]
        w = rm["x2"] - rm["x1"]
        h = rm["y2"] - rm["y1"]
        area = w * h
        is_small = area < 5.5
        if furnished:
            th = 0.11 if is_small else 0.13
            cmds.append(("text", {"at": [rx, round(ry + th * 0.55, 4)], "text": rm["name"], "height": th, "justify": "MC"}))
            cmds.append(("text", {"at": [rx, round(ry - th * 0.85, 4)], "text": f"({area:.1f} m2)", "height": round(th * 0.85, 4), "justify": "MC"}))
        else:
            th = 0.14 if is_small else 0.17
            dh = 0.11 if is_small else 0.13
            cmds.append(("text", {"at": [rx, round(ry + th * 1.0, 4)], "text": rm["name"], "height": th, "justify": "MC"}))
            cmds.append(("text", {"at": [rx, round(ry - dh * 0.3, 4)], "text": f"{w:.2f} x {h:.2f} m", "height": dh, "justify": "MC"}))
            cmds.append(("text", {"at": [rx, round(ry - dh * 1.7, 4)], "text": f"({area:.2f} m2)", "height": dh, "justify": "MC"}))

    # Dimensions on A-DIMS (delegadas a skill arquite-cotas-precisas para 0.000 m de erro)
    cmds.append(("layer.current", {"name": "A-DIMS"}))
    cmds.append(("dimstyle.current", {"name": "METROS"}))

    cotas_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "arquite-cotas-precisas", "scripts"))
    if cotas_dir not in sys.path:
        sys.path.insert(0, cotas_dir)
    from compute_exact_dims import compute_exact_dims

    dims = compute_exact_dims(spec)
    lot_w = dims["lot_w"]
    lot_l = dims["lot_l"]

    # Overall Lot Width & Length
    cmds.append(("dimlinear", {"p1": [0.0, 0.0], "p2": [lot_w, 0.0], "at": [round(lot_w / 2, 2), -1.40]}))
    cmds.append(("dimlinear", {"p1": [0.0, lot_l], "p2": [lot_w, lot_l], "at": [round(lot_w / 2, 2), round(lot_l + 1.40, 2)]}))
    cmds.append(("dimlinear", {"p1": [0.0, 0.0], "p2": [0.0, lot_l], "at": [-1.45, round(lot_l / 2, 2)]}))

    # Vertical chain along right side (exact wall-aligned segments)
    y_right = dims["y_right_chain"]
    for i in range(len(y_right) - 1):
        y_a, y_b = y_right[i], y_right[i + 1]
        cmds.append(("dimlinear", {"p1": [lot_w, y_a], "p2": [lot_w, y_b], "at": [round(lot_w + 0.85, 2), round((y_a + y_b) / 2, 2)]}))

    # Vertical chain along left side (inner offset, before total length)
    y_left = dims["y_left_chain"]
    for i in range(len(y_left) - 1):
        y_a, y_b = y_left[i], y_left[i + 1]
        cmds.append(("dimlinear", {"p1": [0.0, y_a], "p2": [0.0, y_b], "at": [-0.75, round((y_a + y_b) / 2, 2)]}))

    # Horizontal chain along top (exact wall-aligned segments)
    x_top = dims["x_top_chain"]
    for i in range(len(x_top) - 1):
        x_a, x_b = x_top[i], x_top[i + 1]
        cmds.append(("dimlinear", {"p1": [x_a, lot_l], "p2": [x_b, lot_l], "at": [round((x_a + x_b) / 2, 2), round(lot_l + 0.65, 2)]}))

    # Horizontal chain along bottom (exact wall-aligned segments)
    x_bot = dims["x_bot_chain"]
    for i in range(len(x_bot) - 1):
        x_a, x_b = x_bot[i], x_bot[i + 1]
        cmds.append(("dimlinear", {"p1": [x_a, 0.0], "p2": [x_b, 0.0], "at": [round((x_a + x_b) / 2, 2), -0.65]}))

    return cmds


def rect_pts(x1, y1, x2, y2):
    return [[round(x1, 4), round(y1, 4)], [round(x2, 4), round(y1, 4)], [round(x2, 4), round(y2, 4)], [round(x1, 4), round(y2, 4)], [round(x1, 4), round(y1, 4)]]


def build_furniture_and_garden_cmds(spec):
    cmds = []

    # 1. Draw indoor furniture on A-FURN
    cmds.append(("layer.current", {"name": "A-FURN"}))
    for item in spec.get("furniture", []):
        x1, y1, x2, y2 = item["x1"], item["y1"], item["x2"], item["y2"]
        ftype = item["type"]
        facing = item.get("facing", "+x")
        cmds.append(("line", {"points": rect_pts(x1, y1, x2, y2)}))

        if ftype in ("double_bed", "single_bed"):
            # Headboard, pillows, sheet fold
            if facing == "-x":
                cmds.append(("line", {"points": rect_pts(x2 - 0.08, y1, x2, y2)}))
                if ftype == "double_bed":
                    cmds.append(("line", {"points": rect_pts(x2 - 0.38, y1 + 0.12, x2 - 0.12, (y1 + y2) / 2 - 0.05)}))
                    cmds.append(("line", {"points": rect_pts(x2 - 0.38, (y1 + y2) / 2 + 0.05, x2 - 0.12, y2 - 0.12)}))
                else:
                    cmds.append(("line", {"points": rect_pts(x2 - 0.38, y1 + 0.18, x2 - 0.12, y2 - 0.18)}))
                cmds.append(("line", {"points": [[round(x2 - 0.55, 4), y1], [round(x2 - 0.55, 4), y2]]}))
            elif facing == "+x":
                cmds.append(("line", {"points": rect_pts(x1, y1, x1 + 0.08, y2)}))
                cmds.append(("line", {"points": rect_pts(x1 + 0.12, y1 + 0.18, x1 + 0.38, y2 - 0.18)}))
                cmds.append(("line", {"points": [[round(x1 + 0.55, 4), y1], [round(x1 + 0.55, 4), y2]]}))

        elif ftype == "sofa":
            if facing == "-x":
                cmds.append(("line", {"points": rect_pts(x2 - 0.16, y1, x2, y2)}))
                cmds.append(("line", {"points": rect_pts(x1, y1, x2 - 0.16, y1 + 0.14)}))
                cmds.append(("line", {"points": rect_pts(x1, y2 - 0.14, x2 - 0.16, y2)}))
                ym1 = round(y1 + (y2 - y1) / 3.0, 4)
                ym2 = round(y1 + 2.0 * (y2 - y1) / 3.0, 4)
                cmds.append(("line", {"points": [[x1, ym1], [round(x2 - 0.16, 4), ym1]]}))
                cmds.append(("line", {"points": [[x1, ym2], [round(x2 - 0.16, 4), ym2]]}))

        elif ftype == "dining_table":
            # Inner table top + 4 chairs around it
            tx1, ty1, tx2, ty2 = x1 + 0.18, y1 + 0.15, x2 - 0.18, y2 - 0.15
            cmds.append(("line", {"points": rect_pts(tx1, ty1, tx2, ty2)}))
            cx_l = tx1 + 0.12
            cx_r = tx2 - 0.12
            xm = (tx1 + tx2) / 2.0
            # Top & bottom chairs
            cmds.append(("line", {"points": rect_pts(cx_l, ty2 + 0.02, xm - 0.05, y2)}))
            cmds.append(("line", {"points": rect_pts(xm + 0.05, ty2 + 0.02, cx_r, y2)}))
            cmds.append(("line", {"points": rect_pts(cx_l, y1, xm - 0.05, ty1 - 0.02)}))
            cmds.append(("line", {"points": rect_pts(xm + 0.05, y1, cx_r, ty1 - 0.02)}))

        elif ftype == "kitchen_sink":
            # Sink basin + faucet
            ym = (y1 + y2) / 2.0
            cmds.append(("line", {"points": rect_pts(x1 + 0.10, ym - 0.35, x2 - 0.10, ym + 0.35)}))
            cmds.append(("circle", {"center": [round((x1 + x2) / 2, 4), round(ym, 4)], "radius": 0.04}))

        elif ftype == "stove":
            # 4 burners
            for bx in (x1 + 0.18, x2 - 0.18):
                for by in (y1 + 0.18, y2 - 0.18):
                    cmds.append(("circle", {"center": [round(bx, 4), round(by, 4)], "radius": 0.07}))

        elif ftype == "toilet":
            # Cistern + bowl
            cmds.append(("line", {"points": rect_pts(x1 + 0.03, y2 - 0.20, x2 - 0.03, y2 - 0.02)}))
            cmds.append(("circle", {"center": [round((x1 + x2) / 2, 4), round(y1 + 0.22, 4)], "radius": 0.16}))

        elif ftype == "vanity":
            cmds.append(("circle", {"center": [round((x1 + x2) / 2, 4), round((y1 + y2) / 2, 4)], "radius": 0.14}))

        elif ftype == "shower":
            cmds.append(("circle", {"center": [round(x2 - 0.20, 4), round((y1 + y2) / 2, 4)], "radius": 0.08}))
            cmds.append(("line", {"points": [[x1, y1], [x2, y2]]}))
            cmds.append(("line", {"points": [[x1, y2], [x2, y1]]}))

        elif ftype == "washer":
            cmds.append(("circle", {"center": [round((x1 + x2) / 2, 4), round((y1 + y2) / 2, 4)], "radius": 0.20}))

        elif ftype in ("closet", "closet_open", "closet_module"):
            # Internal vertical module dividers + hanging rod centerline
            cw, cd = x2 - x1, y2 - y1
            if cw >= cd:
                n_mods = max(2, min(6, int(round(cw / 0.65))))
                for i in range(1, n_mods):
                    dx = round(x1 + i * cw / n_mods, 4)
                    cmds.append(("line", {"points": [[dx, y1], [dx, y2]]}))
                ym = round((y1 + y2) / 2.0, 4)
                cmds.append(("line", {"points": [[round(x1 + 0.04, 4), ym], [round(x2 - 0.04, 4), ym]]}))
            else:
                n_mods = max(2, min(6, int(round(cd / 0.65))))
                for i in range(1, n_mods):
                    dy = round(y1 + i * cd / n_mods, 4)
                    cmds.append(("line", {"points": [[x1, dy], [x2, dy]]}))
                xm = round((x1 + x2) / 2.0, 4)
                cmds.append(("line", {"points": [[xm, round(y1 + 0.04, 4)], [xm, round(y2 - 0.04, 4)]]}))

        elif ftype == "wardrobe":
            # Door division lines along the major axis + front door leaf indicator
            ww, wd = x2 - x1, y2 - y1
            if ww >= wd:
                n_doors = max(2, min(6, int(round(ww / 0.55))))
                for i in range(1, n_doors):
                    dx = round(x1 + i * ww / n_doors, 4)
                    cmds.append(("line", {"points": [[dx, y1], [dx, y2]]}))
                fy = round(y2 - 0.04, 4) if facing == "+y" else round(y1 + 0.04, 4)
                cmds.append(("line", {"points": [[x1, fy], [x2, fy]]}))
            else:
                n_doors = max(2, min(6, int(round(wd / 0.55))))
                for i in range(1, n_doors):
                    dy = round(y1 + i * wd / n_doors, 4)
                    cmds.append(("line", {"points": [[x1, dy], [x2, dy]]}))
                fx = round(x2 - 0.04, 4) if facing == "+x" else round(x1 + 0.04, 4)
                cmds.append(("line", {"points": [[fx, y1], [fx, y2]]}))

    # 2. Draw garden, relaxation area & car on A-LAND
    cmds.append(("layer.current", {"name": "A-LAND"}))
    for g in spec.get("garden", []):
        gtype = g["type"]
        if gtype == "tree":
            cx, cy, r = g["cx"], g["cy"], g["r"]
            cmds.append(("circle", {"center": [cx, cy], "radius": r}))
            cmds.append(("circle", {"center": [cx, cy], "radius": round(r * 0.65, 4)}))
            cmds.append(("circle", {"center": [cx, cy], "radius": round(r * 0.15, 4)}))
            for ang_deg in range(0, 360, 45):
                ang = math.radians(ang_deg)
                cmds.append((
                    "line",
                    {
                        "points": [
                            [round(cx + r * 0.15 * math.cos(ang), 4), round(cy + r * 0.15 * math.sin(ang), 4)],
                            [round(cx + r * 0.90 * math.cos(ang), 4), round(cy + r * 0.90 * math.sin(ang), 4)],
                        ]
                    },
                ))
        elif gtype == "deck":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            cmds.append(("line", {"points": rect_pts(x1, y1, x2, y2)}))
            # Deck wood plank lines
            y_curr = y1 + 0.25
            while y_curr < y2 - 0.10:
                cmds.append(("line", {"points": [[x1, round(y_curr, 4)], [x2, round(y_curr, 4)]]}))
                y_curr += 0.25
        elif gtype == "pergola":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            cmds.append(("line", {"points": rect_pts(x1, y1, x2, y2)}))
            # 4 corner posts
            for px in (x1, x2 - 0.15):
                for py in (y1, y2 - 0.15):
                    cmds.append(("line", {"points": rect_pts(px, py, px + 0.15, py + 0.15)}))
        elif gtype == "car":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            cmds.append(("line", {"points": rect_pts(x1, y1, x2, y2)}))
            # Windshield and roof outline
            cmds.append(("line", {"points": rect_pts(x1 + 0.18, y1 + 0.95, x2 - 0.18, y2 - 0.75)}))
            cmds.append(("line", {"points": [[x1, round(y1 + 0.90, 4)], [round(x1 + 0.18, 4), round(y1 + 0.95, 4)]]}))
            cmds.append(("line", {"points": [[x2, round(y1 + 0.90, 4)], [round(x2 - 0.18, 4), round(y1 + 0.95, 4)]]}))
        elif gtype == "ofuro":
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            cx = round((x1 + x2) / 2.0, 4)
            cy = round((y1 + y2) / 2.0, 4)
            r = round(min(x2 - x1, y2 - y1) / 2.0, 4)
            cmds.append(("circle", {"center": [cx, cy], "radius": r}))
            cmds.append(("circle", {"center": [cx, cy], "radius": round(r * 0.86, 4)}))
            cmds.append(("circle", {"center": [cx, cy], "radius": round(r * 0.58, 4)}))
        elif gtype in ("pool", "pond"):
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            # Outer athermic coping border & inner pool basin
            cmds.append(("line", {"points": rect_pts(x1, y1, x2, y2)}))
            cmds.append(("line", {"points": rect_pts(x1 + 0.14, y1 + 0.14, x2 - 0.14, y2 - 0.14)}))
            # Pool entry steps (degraus/prainha) on the south end
            for step_y in (y1 + 0.36, y1 + 0.58, y1 + 0.80):
                cmds.append(("line", {"points": [[round(x1 + 0.14, 4), round(step_y, 4)], [round(x2 - 0.14, 4), round(step_y, 4)]]}))
            # Subtle water reflection lines
            ym = round((y1 + y2) / 2.0, 4)
            cmds.append(("line", {"points": [[round(x1 + 0.35, 4), ym], [round(x2 - 0.35, 4), round(ym + 0.35, 4)]]}))
            cmds.append(("line", {"points": [[round(x1 + 0.45, 4), round(ym + 0.45, 4)], [round(x2 - 0.45, 4), round(ym + 0.80, 4)]]}))
        else:
            x1, y1, x2, y2 = g["x1"], g["y1"], g["x2"], g["y2"]
            cmds.append(("line", {"points": rect_pts(x1, y1, x2, y2)}))
            cmds.append(("line", {"points": rect_pts(x1 + 0.08, y1 + 0.08, x2 - 0.08, y2 - 0.08)}))

    # Stepping stones ONLY in designated open garden corridors (never overlapping house or cars!)
    rooms_by_id = {r["id"]: r for r in spec.get("rooms", [])}
    lot_l = float(spec["lot"]["length"])
    lot_w = float(spec["lot"]["width"])
    if "jardim_lateral" in rooms_by_id and lot_l <= 20.5:
        for sy in [1.20, 2.00, 2.80, 3.60, 4.40, 5.40, 6.30, 7.20, 8.10, 9.00, 9.90, 10.80, 11.70, 12.60, 13.50, 14.40]:
            cmds.append(("line", {"points": rect_pts(1.65, sy, 2.15, sy + 0.45)}))
    elif "corredor_acesso" in rooms_by_id:
        corr = rooms_by_id["corredor_acesso"]
        sy = corr["y1"] + 0.35
        while sy < corr["y2"] - 0.55:
            cmds.append(("line", {"points": rect_pts(corr["x1"] + 0.18, sy, corr["x2"] - 0.18, sy + 0.48)}))
            sy += 0.72
        for sy_f in [0.45, 1.15, 1.85, 2.55]:
            cmds.append(("line", {"points": rect_pts(lot_w - 1.15, sy_f, lot_w - 0.35, sy_f + 0.48)}))

    return cmds


def run_cadcraft(cmd_tuples, out_dxf, exports=()):
    # Chunk commands to stay safely below Windows 32K CreateProcess command-line limit
    chunks = []
    curr_chunk = []
    curr_len = 0
    for cid, payload in cmd_tuples:
        cmd_str = f"{cid} {json.dumps(payload, ensure_ascii=False)}"
        if curr_chunk and curr_len + len(cmd_str) + 12 > 18000:
            chunks.append(curr_chunk)
            curr_chunk = []
            curr_len = 0
        curr_chunk.append(cmd_str)
        curr_len += len(cmd_str) + 12
    if curr_chunk:
        chunks.append(curr_chunk)

    for idx, chunk in enumerate(chunks):
        args = [CLI_PATH, "run", "--metric"] if idx == 0 else [CLI_PATH, "run", out_dxf]
        for cmd_str in chunk:
            args.extend(["--cmd", cmd_str])
        args.extend(["--save", out_dxf])
        res = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0:
            raise RuntimeError(f"CADCraft run (chunk {idx}) failed: {res.stderr}\n{res.stdout}")
    for exp_path in exports:
        conv_args = [CLI_PATH, "convert", out_dxf, exp_path]
        if not exp_path.lower().endswith((".dwg", ".dxf")):
            conv_args.extend(["--view", "extents"])
        res = subprocess.run(conv_args, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0:
            raise RuntimeError(f"CADCraft convert {exp_path} failed: {res.stderr}")


def main(spec_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    base_cmds = build_base_cmds(spec)
    anno_cmds = build_anno_cmds(spec, furnished=False)
    anno_furn_cmds = build_anno_cmds(spec, furnished=True)
    furn_cmds = build_furniture_and_garden_cmds(spec)

    # 1. Planta Baixa Base (Limpa)
    limpa_dxf = os.path.join(out_dir, "01_ARQ_planta_baixa.dxf")
    run_cadcraft(
        base_cmds,
        limpa_dxf,
        exports=[
            os.path.join(out_dir, "01_ARQ_planta_baixa.dwg"),
            os.path.join(out_dir, "01_ARQ_planta_baixa.png"),
            os.path.join(out_dir, "01_ARQ_planta_baixa.svg"),
            os.path.join(out_dir, "01_ARQ_planta_baixa.pdf"),
        ],
    )
    print("[OK] Gerada 01_ARQ_planta_baixa:", limpa_dxf)

    # 2. Planta Baixa Cotada (Dimensoes)
    dim_dxf = os.path.join(out_dir, "02_ARQ_planta_baixa_cotada.dxf")
    run_cadcraft(
        base_cmds + anno_cmds,
        dim_dxf,
        exports=[
            os.path.join(out_dir, "02_ARQ_planta_baixa_cotada.dwg"),
            os.path.join(out_dir, "02_ARQ_planta_baixa_cotada.png"),
            os.path.join(out_dir, "02_ARQ_planta_baixa_cotada.svg"),
            os.path.join(out_dir, "02_ARQ_planta_baixa_cotada.pdf"),
        ],
    )
    print("[OK] Gerada 02_ARQ_planta_baixa_cotada:", dim_dxf)

    # 3. Planta Baixa Layout & Paisagismo (Mobiliada e Jardim)
    mob_dxf = os.path.join(out_dir, "03_ARQ_planta_layout_paisagismo.dxf")
    run_cadcraft(
        base_cmds + furn_cmds + anno_furn_cmds,
        mob_dxf,
        exports=[
            os.path.join(out_dir, "03_ARQ_planta_layout_paisagismo.dwg"),
            os.path.join(out_dir, "03_ARQ_planta_layout_paisagismo.png"),
            os.path.join(out_dir, "03_ARQ_planta_layout_paisagismo.svg"),
            os.path.join(out_dir, "03_ARQ_planta_layout_paisagismo.pdf"),
        ],
    )
    print("[OK] Gerada 03_ARQ_planta_layout_paisagismo:", mob_dxf)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python generate_cad_plans.py <project_spec.json> <out_dir>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
