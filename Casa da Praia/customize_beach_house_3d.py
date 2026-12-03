"""
Pós-processamento 3D específico para Casa de Praia em Condomínio (10x30m):
1. Converte os muros perimetrais em muro baixo de 1,00 m de altura imitando cerca praiana
   (base de alvenaria 0,25 m + pilaretes espaçados + réguas horizontais de madeira/cerca até 1,00 m).
2. Modela o portão pequeno de madeira para entrada de carro (1,00 m de altura, folha dupla ripada)
   e o portão pequeno de madeira para entrada de pedestres (1,00 m de altura) na frente do terreno.
3. Modela a Ducha Externa de praia/piscina com estrado de madeira drenante, coluna de aço inox
   e chuveirão redondo acoplado à parede externa do banheiro da piscina.
4. Destaca os painéis Blindex da área gourmet aberta com trilhos de alumínio e puxadores cromados.
"""
import json
import sys
import bpy


def get_or_make_col(name):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def make_mat(name, color, roughness=0.45, metallic=0.0, transmission=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if out is None:
            out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if transmission > 0 and "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    m.diffuse_color = (*color, 1.0)
    return m


def add_box(name, x1, y1, z1, x2, y2, z2, mat, col, bevel=0.005):
    w = max(0.005, x2 - x1)
    d = max(0.005, y2 - y1)
    h = max(0.005, z2 - z1)
    bpy.ops.mesh.primitive_cube_add(
        size=1.0, location=((x1 + x2) / 2.0, (y1 + y2) / 2.0, (z1 + z2) / 2.0)
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (w, d, h)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_cyl(name, cx, cy, z1, z2, r, mat, col):
    h = max(0.005, z2 - z1)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=r, depth=h, location=(cx, cy, (z1 + z2) / 2.0)
    )
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def build_fence_segment_h(prefix, x1, x2, y, t, h_tot, mats, col):
    """Muro de 1,00m imitando cerca praiana (base 0.28m + pilaretes + 3 travessas ripadas)."""
    if x2 - x1 < 0.05:
        return
    # Base baixa de alvenaria branca praiana
    add_box(f"{prefix}_base", x1, y, 0.02, x2, y + t, 0.28, mats["mureta"], col, bevel=0.008)
    # Pilaretes verticais a cada ~2.0m
    length = x2 - x1
    n_spans = max(1, int(round(length / 2.0)))
    step = length / n_spans
    for i in range(n_spans + 1):
        px = x1 + i * step
        px1 = max(x1, px - 0.07)
        px2 = min(x2, px + 0.07)
        add_box(f"{prefix}_post_{i}", px1, y - 0.01, 0.28, px2, y + t + 0.01, h_tot, mats["mureta"], col, bevel=0.006)
        add_box(f"{prefix}_cap_{i}", px1 - 0.015, y - 0.025, h_tot, px2 + 0.015, y + t + 0.025, h_tot + 0.03, mats["cap"], col, bevel=0.004)
    # 3 réguas horizontais estilo cerca praiana (entre 0.36m e 0.94m)
    ym = y + t / 2.0
    for idx, rz in enumerate([0.38, 0.62, 0.86]):
        add_box(f"{prefix}_rail_{idx}", x1, ym - 0.025, rz, x2, ym + 0.025, rz + 0.11, mats["fence_wood"], col, bevel=0.005)


def build_fence_segment_v(prefix, y1, y2, x, t, h_tot, mats, col):
    if y2 - y1 < 0.05:
        return
    add_box(f"{prefix}_base", x, y1, 0.02, x + t, y2, 0.28, mats["mureta"], col, bevel=0.008)
    length = y2 - y1
    n_spans = max(1, int(round(length / 2.4)))
    step = length / n_spans
    for i in range(n_spans + 1):
        py = y1 + i * step
        py1 = max(y1, py - 0.07)
        py2 = min(y2, py + 0.07)
        add_box(f"{prefix}_post_{i}", x - 0.01, py1, 0.28, x + t + 0.01, py2, h_tot, mats["mureta"], col, bevel=0.006)
        add_box(f"{prefix}_cap_{i}", x - 0.025, py1 - 0.015, h_tot, x + t + 0.025, py2 + 0.015, h_tot + 0.03, mats["cap"], col, bevel=0.004)
    xm = x + t / 2.0
    for idx, rz in enumerate([0.38, 0.62, 0.86]):
        add_box(f"{prefix}_rail_{idx}", xm - 0.025, y1, rz, xm + 0.025, y2, rz + 0.11, mats["fence_wood"], col, bevel=0.005)


def build_wood_gate(prefix, x1, x2, y, t, h_tot, double_leaf, mats, col):
    """Portão pequeno de madeira (1,00 m de altura) com moldura, ripas verticais e ferragens."""
    ym = y + t / 2.0
    # Pilares de madeira/alvenaria laterais
    add_box(f"{prefix}_pillar_l", x1 - 0.06, y - 0.02, 0.02, x1 + 0.02, y + t + 0.02, h_tot + 0.04, mats["gate_frame"], col)
    add_box(f"{prefix}_pillar_r", x2 - 0.02, y - 0.02, 0.02, x2 + 0.06, y + t + 0.02, h_tot + 0.04, mats["gate_frame"], col)

    leaves = []
    if double_leaf:
        xm = (x1 + x2) / 2.0
        leaves.append(("L", x1 + 0.04, xm - 0.015))
        leaves.append(("R", xm + 0.015, x2 - 0.04))
    else:
        leaves.append(("S", x1 + 0.04, x2 - 0.04))

    for tag, lx1, lx2 in leaves:
        # Travessas horizontais inferior e superior da folha
        add_box(f"{prefix}_{tag}_bot", lx1, ym - 0.025, 0.12, lx2, ym + 0.025, 0.20, mats["gate_frame"], col)
        add_box(f"{prefix}_{tag}_top", lx1, ym - 0.025, h_tot - 0.12, lx2, ym + 0.025, h_tot - 0.04, mats["gate_frame"], col)
        # Ripas verticais de madeira
        lw = lx2 - lx1
        n_slats = max(4, int(lw / 0.11))
        step = lw / n_slats
        for s in range(n_slats):
            sx1 = lx1 + s * step + 0.012
            sx2 = lx1 + (s + 1) * step - 0.012
            add_box(f"{prefix}_{tag}_slat_{s}", sx1, ym - 0.018, 0.08, sx2, ym + 0.018, h_tot, mats["gate_wood"], col, bevel=0.004)
        # Maçaneta / puxador preto
        hx = lx2 - 0.08 if tag != "R" else lx1 + 0.08
        add_box(f"{prefix}_{tag}_handle", hx - 0.015, ym - 0.045, h_tot * 0.65, hx + 0.015, ym + 0.045, h_tot * 0.78, mats["metal_dark"], col)


def main():
    argv = sys.argv
    if "--" not in argv:
        return
    args = argv[argv.index("--") + 1 :]
    spec_path = args[0]
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    bf = spec.get("beach_house_features", {})
    h_perim = bf.get("perimeter_wall_height", 1.0)
    col_lot = get_or_make_col("01_Terreno_e_Muros")
    col_gard = get_or_make_col("05_Jardim_e_Area_Relaxante")
    col_open = get_or_make_col("03_Portas_e_Janelas")

    mats = {
        "mureta": make_mat("Praia_Mureta_Branca", (0.94, 0.93, 0.89), roughness=0.72),
        "cap": make_mat("Praia_Pingadeira_Pedra", (0.82, 0.79, 0.72), roughness=0.55),
        "fence_wood": make_mat("Praia_Cerca_Madeira_Clara", (0.88, 0.84, 0.76), roughness=0.62),
        "gate_wood": make_mat("Praia_Portao_Madeira_Cumaru", (0.58, 0.36, 0.19), roughness=0.48),
        "gate_frame": make_mat("Praia_Portao_Madeira_Escura", (0.42, 0.25, 0.13), roughness=0.52),
        "metal_dark": make_mat("Praia_Metal_Preto", (0.09, 0.09, 0.10), roughness=0.35, metallic=0.8),
        "inox": make_mat("Praia_Inox_Ducha", (0.82, 0.84, 0.86), roughness=0.18, metallic=0.95),
        "deck_shower": make_mat("Praia_Estrado_Ducha", (0.52, 0.33, 0.18), roughness=0.50),
    }

    # 1. Remover muros perimetrais altos padrão (2.20m) e brita do corredor direito (usuário pediu corredor direito gramado)
    perim_prefixes = ("wh_lot_south", "wh_lot_north", "wv_lot_west", "wv_lot_east", "Corredor_Brita_Dir")
    to_remove = [o for o in bpy.data.objects if any(o.name.startswith(p) for p in perim_prefixes)]
    for o in to_remove:
        bpy.data.objects.remove(o, do_unlink=True)

    # Frente (Sul, y=0.0) recortada nos 2 portões de madeira
    cg = bf.get("car_gate", {"x1": 0.6, "x2": 3.6, "y": 0.0, "height": 1.0})
    pg = bf.get("pedestrian_gate", {"x1": 7.4, "x2": 8.4, "y": 0.0, "height": 1.0})
    build_fence_segment_h("cerca_sul_0", 0.0, cg["x1"], 0.0, 0.15, h_perim, mats, col_lot)
    build_fence_segment_h("cerca_sul_1", cg["x2"], pg["x1"], 0.0, 0.15, h_perim, mats, col_lot)
    build_fence_segment_h("cerca_sul_2", pg["x2"], 10.0, 0.0, 0.15, h_perim, mats, col_lot)

    # Fundos (Norte) e Laterais (Oeste e Leste) — todos com 1,00 m estilo cerca
    build_fence_segment_h("cerca_norte", 0.0, 10.0, 29.85, 0.15, h_perim, mats, col_lot)
    build_fence_segment_v("cerca_oeste", 0.15, 29.85, 0.0, 0.15, h_perim, mats, col_lot)
    build_fence_segment_v("cerca_leste", 0.15, 29.85, 9.85, 0.15, h_perim, mats, col_lot)

    # 2. Portão Pequeno de Madeira para Carro + Portão Pequeno de Madeira para Pedestre
    build_wood_gate("Portao_Madeira_Carro", cg["x1"], cg["x2"], 0.0, 0.15, cg.get("height", 1.0), True, mats, col_lot)
    build_wood_gate("Portao_Madeira_Pedestre", pg["x1"], pg["x2"], 0.0, 0.15, pg.get("height", 1.0), False, mats, col_lot)

    # 3. Ducha Externa de Praia / Piscina acoplada à parede Oeste do Banheiro da Área de Lazer
    sh = bf.get("outdoor_shower", {"x1": 6.45, "y1": 24.75, "x2": 7.35, "y2": 25.85})
    sx1, sy1, sx2, sy2 = sh["x1"], sh["y1"], sh["x2"], sh["y2"]
    # Estrado de madeira ripado drenante
    for i in range(6):
        rx1 = sx1 + i * ((sx2 - sx1) / 6.0) + 0.01
        rx2 = sx1 + (i + 1) * ((sx2 - sx1) / 6.0) - 0.01
        add_box(f"Ducha_Ext_Estrado_{i}", rx1, sy1, 0.02, rx2, sy2, 0.075, mats["deck_shower"], col_gard, bevel=0.004)
    # Coluna de inox e chuveirão voltado para a piscina (-x)
    cy = (sy1 + sy2) / 2.0
    add_cyl("Ducha_Ext_Coluna", sx2 - 0.06, cy, 0.075, 2.25, 0.022, mats["inox"], col_gard)
    add_box("Ducha_Ext_Braco", sx2 - 0.42, cy - 0.018, 2.20, sx2 - 0.05, cy + 0.018, 2.24, mats["inox"], col_gard)
    add_cyl("Ducha_Ext_Chuveirao", sx2 - 0.42, cy, 2.15, 2.20, 0.13, mats["inox"], col_gard)
    add_cyl("Ducha_Ext_Registro", sx2 - 0.08, cy, 1.12, 1.18, 0.04, mats["inox"], col_gard)

    # 4. Puxadores cromados e trilho superior nos Blindex da Área Gourmet (frente Sul voltada p/ piscina)
    add_box("Blindex_Trilho_Sul", 1.35, 11.34, 2.40, 7.20, 11.42, 2.46, mats["inox"], col_open)
    add_box("Blindex_Puxador_Esq", 3.22, 11.30, 0.95, 3.25, 11.44, 1.55, mats["inox"], col_open)

    # 5. Pisadas de acesso do Portão de Pedestre até o Deck da Piscina e Área Gourmet
    for idx, (px, py) in enumerate([
        (8.1, 0.7), (8.1, 1.5), (8.1, 2.3), (8.1, 3.1), (8.1, 3.9), (8.1, 4.7), (7.6, 5.5)
    ]):
        add_box(f"Pisada_Pedestre_Praia_{idx}", px - 0.35, py - 0.22, 0.02, px + 0.35, py + 0.22, 0.055, mats["cap"], col_gard, bevel=0.01)

    bpy.ops.wm.save_mainfile()
    print("[OK] Personalizacoes 3D da Casa de Praia aplicadas com sucesso (Muro-Cerca 1m, Portoes de Madeira, Blindex e Ducha Externa)!")


if __name__ == "__main__":
    main()
