"""
plant_catalog.py — Catálogo completo das 100 novas plantas ornamentais solicitadas,
divididas em 7 grupos botânicos, com cores, formas e proporções fiéis a cada espécie.
(Os 5 itens já existentes — arvore_ipe_ornamental, costela_de_adao, arbusto_buxinho,
planta_rosa e girassol — são preservados sem duplicação.)
"""

from __future__ import annotations

PLANTS: list[dict] = [
    # =========================================================================
    # 1. ÁRVORES ORNAMENTAIS (14 novas; Ipê-amarelo já existe)
    # =========================================================================
    {"slug": "ipe_roxo", "name": "Ipê-roxo", "kind": "tree", "height": 2.9, "crown_style": "round",
     "leaf_rgb": (0.14, 0.30, 0.10), "flower_rgbs": [(0.58, 0.14, 0.52), (0.72, 0.24, 0.64)], "foliage_density": 0.45, "seed": 11},
    {"slug": "pata_de_vaca", "name": "Pata-de-vaca", "kind": "tree", "height": 2.6, "crown_style": "round",
     "leaf_rgb": (0.16, 0.38, 0.14), "flower_rgbs": [(0.94, 0.94, 0.96), (0.86, 0.70, 0.88)], "foliage_density": 0.85, "seed": 12},
    {"slug": "cerejeira", "name": "Cerejeira", "kind": "tree", "height": 2.7, "crown_style": "umbrella",
     "leaf_rgb": (0.20, 0.36, 0.16), "flower_rgbs": [(0.96, 0.68, 0.78), (0.98, 0.82, 0.88)], "foliage_density": 0.40, "seed": 13},
    {"slug": "jabuticabeira", "name": "Jabuticabeira", "kind": "tree", "height": 2.5, "crown_style": "round",
     "leaf_rgb": (0.12, 0.35, 0.10), "fruit_rgb": (0.06, 0.03, 0.08), "cauliflory": True, "bark_light": (0.48, 0.36, 0.25), "seed": 14},
    {"slug": "magnolia", "name": "Magnólia", "kind": "tree", "height": 2.6, "crown_style": "round",
     "leaf_rgb": (0.09, 0.28, 0.09), "flower_rgbs": [(0.96, 0.94, 0.90), (0.92, 0.66, 0.76)], "foliage_density": 0.85, "seed": 15},
    {"slug": "aceroleira", "name": "Aceroleira", "kind": "tree", "height": 2.3, "crown_style": "round",
     "leaf_rgb": (0.13, 0.36, 0.11), "fruit_rgb": (0.84, 0.08, 0.06), "seed": 16},
    {"slug": "manaca_da_serra", "name": "Manacá-da-serra", "kind": "tree", "height": 2.6, "crown_style": "round",
     "leaf_rgb": (0.12, 0.32, 0.10), "flower_rgbs": [(0.95, 0.95, 0.97), (0.82, 0.42, 0.76), (0.46, 0.14, 0.64)], "foliage_density": 0.65, "seed": 17},
    {"slug": "reseda", "name": "Resedá", "kind": "tree", "height": 2.5, "crown_style": "round",
     "leaf_rgb": (0.16, 0.36, 0.12), "flower_rgbs": [(0.86, 0.24, 0.56), (0.94, 0.46, 0.70)], "foliage_density": 0.65, "seed": 18},
    {"slug": "flamboyant", "name": "Flamboyant", "kind": "tree", "height": 3.0, "crown_style": "umbrella",
     "leaf_rgb": (0.14, 0.38, 0.10), "flower_rgbs": [(0.92, 0.16, 0.04), (0.98, 0.40, 0.05)], "foliage_density": 0.55, "seed": 19},
    {"slug": "oiti", "name": "Oiti", "kind": "tree", "height": 2.9, "crown_style": "round",
     "leaf_rgb": (0.10, 0.32, 0.09), "foliage_density": 1.2, "seed": 20},
    {"slug": "quaresmeira", "name": "Quaresmeira", "kind": "tree", "height": 2.7, "crown_style": "round",
     "leaf_rgb": (0.13, 0.31, 0.11), "flower_rgbs": [(0.42, 0.12, 0.68), (0.56, 0.20, 0.78)], "foliage_density": 0.60, "seed": 21},
    {"slug": "escova_de_garrafa", "name": "Escova-de-garrafa", "kind": "tree", "height": 2.4, "crown_style": "round",
     "leaf_rgb": (0.16, 0.36, 0.14), "flower_rgbs": [(0.88, 0.08, 0.08)], "bottlebrush": True, "foliage_density": 0.85, "seed": 22},
    {"slug": "pitangueira", "name": "Pitangueira", "kind": "tree", "height": 2.4, "crown_style": "round",
     "leaf_rgb": (0.14, 0.36, 0.10), "fruit_rgb": (0.86, 0.14, 0.06), "seed": 23},
    {"slug": "oliveira", "name": "Oliveira", "kind": "tree", "height": 2.6, "crown_style": "twisted",
     "leaf_rgb": (0.34, 0.44, 0.32), "bark_light": (0.42, 0.39, 0.35), "bark_dark": (0.22, 0.20, 0.18), "foliage_density": 1.0, "seed": 24},

    # =========================================================================
    # 2. PALMEIRAS E PLANTAS TROPICAIS (14 novas; Costela-de-adão já existe)
    # =========================================================================
    {"slug": "palmeira_areca", "name": "Palmeira Areca", "kind": "palm", "height": 2.1, "stems": 4, "palm_style": "pinnate",
     "leaf_rgb": (0.18, 0.44, 0.12), "trunk_rgb": (0.36, 0.42, 0.22), "in_pot": True, "seed": 31},
    {"slug": "palmeira_fenix", "name": "Palmeira Fênix", "kind": "palm", "height": 2.3, "stems": 1, "palm_style": "pinnate",
     "leaf_rgb": (0.11, 0.34, 0.10), "trunk_rgb": (0.30, 0.22, 0.15), "in_pot": False, "seed": 32},
    {"slug": "palmeira_imperial", "name": "Palmeira Imperial", "kind": "palm", "height": 3.4, "stems": 1, "palm_style": "pinnate",
     "leaf_rgb": (0.12, 0.36, 0.11), "trunk_rgb": (0.58, 0.56, 0.52), "in_pot": False, "seed": 33},
    {"slug": "palmeira_rafis", "name": "Palmeira Ráfis", "kind": "palm", "height": 1.7, "stems": 5, "palm_style": "fan",
     "leaf_rgb": (0.08, 0.28, 0.08), "trunk_rgb": (0.26, 0.19, 0.12), "in_pot": True, "seed": 34},
    {"slug": "palmeira_leque", "name": "Palmeira Leque", "kind": "palm", "height": 2.2, "stems": 1, "palm_style": "fan",
     "leaf_rgb": (0.14, 0.38, 0.12), "trunk_rgb": (0.34, 0.27, 0.20), "in_pot": True, "seed": 35},
    {"slug": "palmeira_azul", "name": "Palmeira Azul", "kind": "palm", "height": 2.6, "stems": 1, "palm_style": "fan",
     "leaf_rgb": (0.28, 0.46, 0.48), "trunk_rgb": (0.40, 0.38, 0.36), "in_pot": False, "seed": 36},
    {"slug": "palmeira_garrafa", "name": "Palmeira Garrafa", "kind": "palm", "height": 2.3, "stems": 1, "palm_style": "bottle",
     "leaf_rgb": (0.14, 0.36, 0.12), "trunk_rgb": (0.52, 0.48, 0.42), "in_pot": False, "seed": 37},
    {"slug": "arvore_do_viajante", "name": "Árvore-do-viajante", "kind": "palm", "height": 2.8, "stems": 1, "palm_style": "traveler",
     "leaf_rgb": (0.12, 0.38, 0.11), "trunk_rgb": (0.36, 0.30, 0.22), "in_pot": False, "seed": 38},
    {"slug": "estrelicia", "name": "Estrelícia", "kind": "tropical", "leaf_rgb": (0.11, 0.34, 0.12),
     "leaf_len": 0.46, "leaf_wid": 0.17, "n_leaves": 9, "trop_flower": "strelitzia", "pot_style": "cream", "seed": 39},
    {"slug": "filodendro", "name": "Filodendro", "kind": "tropical", "leaf_rgb": (0.08, 0.30, 0.09),
     "leaf_len": 0.38, "leaf_wid": 0.24, "n_leaves": 11, "pot_style": "concrete", "seed": 40},
    {"slug": "orelha_de_elefante", "name": "Orelha-de-elefante", "kind": "tropical", "leaf_rgb": (0.12, 0.38, 0.10),
     "leaf_len": 0.56, "leaf_wid": 0.38, "n_leaves": 7, "pot_style": "terracotta", "seed": 41},
    {"slug": "xanadu", "name": "Xanadu", "kind": "tropical", "leaf_rgb": (0.10, 0.35, 0.10),
     "leaf_len": 0.34, "leaf_wid": 0.18, "n_leaves": 15, "pot_style": "dark", "seed": 42},
    {"slug": "jiboia", "name": "Jiboia", "kind": "tropical", "leaf_rgb": (0.20, 0.46, 0.14),
     "leaf_len": 0.24, "leaf_wid": 0.16, "n_leaves": 16, "pot_style": "cream", "seed": 43},
    {"slug": "anturio", "name": "Antúrio", "kind": "tropical", "leaf_rgb": (0.08, 0.28, 0.08),
     "leaf_len": 0.28, "leaf_wid": 0.18, "n_leaves": 9, "trop_flower": "anthurium", "pot_style": "white", "seed": 44},

    # =========================================================================
    # 3. ARBUSTOS E CERCAS VIVAS (14 novos; Buxinho já existe)
    # =========================================================================
    {"slug": "podocarpo", "name": "Podocarpo", "kind": "shrub", "shrub_style": "hedge", "height": 1.35, "leaf_rgb": (0.10, 0.30, 0.09), "seed": 51},
    {"slug": "clusia", "name": "Clúsia", "kind": "shrub", "shrub_style": "hedge", "height": 1.15, "leaf_rgb": (0.14, 0.38, 0.11), "seed": 52},
    {"slug": "pingo_de_ouro", "name": "Pingo-de-ouro", "kind": "shrub", "shrub_style": "hedge", "height": 0.80, "leaf_rgb": (0.58, 0.72, 0.08), "seed": 53},
    {"slug": "murta", "name": "Murta", "kind": "shrub", "shrub_style": "bush", "height": 1.05, "leaf_rgb": (0.10, 0.32, 0.09), "flower_rgb": (0.96, 0.96, 0.94), "seed": 54},
    {"slug": "hibisco", "name": "Hibisco", "kind": "shrub", "shrub_style": "bush", "height": 1.10, "leaf_rgb": (0.12, 0.34, 0.09), "flower_rgb": (0.88, 0.06, 0.12), "seed": 55},
    {"slug": "ixora", "name": "Ixora", "kind": "shrub", "shrub_style": "bush", "height": 0.90, "leaf_rgb": (0.10, 0.30, 0.09), "flower_rgb": (0.94, 0.26, 0.06), "seed": 56},
    {"slug": "azaleia", "name": "Azaleia", "kind": "shrub", "shrub_style": "bush", "height": 0.92, "leaf_rgb": (0.13, 0.32, 0.10), "flower_rgb": (0.88, 0.18, 0.48), "seed": 57},
    {"slug": "camelia", "name": "Camélia", "kind": "shrub", "shrub_style": "bush", "height": 1.05, "leaf_rgb": (0.08, 0.26, 0.08), "flower_rgb": (0.94, 0.46, 0.62), "seed": 58},
    {"slug": "gardenia", "name": "Gardênia", "kind": "shrub", "shrub_style": "bush", "height": 0.95, "leaf_rgb": (0.07, 0.26, 0.07), "flower_rgb": (0.97, 0.96, 0.91), "seed": 59},
    {"slug": "pitosporo", "name": "Pitosporo", "kind": "shrub", "shrub_style": "bush", "height": 0.95, "leaf_rgb": (0.24, 0.44, 0.22), "seed": 60},
    {"slug": "primavera", "name": "Primavera", "kind": "shrub", "shrub_style": "bush", "height": 1.20, "leaf_rgb": (0.13, 0.32, 0.10), "flower_rgb": (0.82, 0.06, 0.46), "seed": 61},
    {"slug": "cheflera", "name": "Cheflera", "kind": "shrub", "shrub_style": "bush", "height": 1.15, "leaf_rgb": (0.18, 0.42, 0.12), "pot_style": "cream", "seed": 62},
    {"slug": "dracena", "name": "Dracena", "kind": "shrub", "shrub_style": "dracaena", "height": 1.25, "leaf_rgb": (0.14, 0.36, 0.12), "pot_style": "concrete", "seed": 63},
    {"slug": "pleomele", "name": "Pleomele", "kind": "shrub", "shrub_style": "dracaena", "height": 1.20, "leaf_rgb": (0.26, 0.48, 0.14), "pot_style": "cream", "seed": 64},

    # =========================================================================
    # 4. FLORES E PLANTAS ORNAMENTAIS (18 novas; Rosa e Girassol já existem)
    # =========================================================================
    {"slug": "lavanda", "name": "Lavanda", "kind": "flower", "flower_type": "spike", "flower_rgb": (0.48, 0.26, 0.78), "leaf_rgb": (0.28, 0.40, 0.32), "pot_style": "terracotta", "seed": 71},
    {"slug": "agapanto", "name": "Agapanto", "kind": "flower", "flower_type": "umbel", "flower_rgb": (0.34, 0.42, 0.88), "leaf_rgb": (0.14, 0.38, 0.12), "pot_style": "cream", "seed": 72},
    {"slug": "bromelia", "name": "Bromélia", "kind": "flower", "flower_type": "rosette", "flower_rgb": (0.90, 0.14, 0.08), "leaf_rgb": (0.12, 0.34, 0.10), "pot_style": "dark", "seed": 73},
    {"slug": "orquidea", "name": "Orquídea", "kind": "flower", "flower_type": "orchid", "flower_rgb": (0.94, 0.90, 0.96), "flower_rgb2": (0.78, 0.14, 0.50), "pot_style": "white", "seed": 74},
    {"slug": "gerbera", "name": "Gérbera", "kind": "flower", "flower_type": "daisy", "flower_rgb": (0.96, 0.32, 0.12), "flower_rgb2": (0.16, 0.08, 0.03), "pot_style": "cream", "seed": 75},
    {"slug": "margarida", "name": "Margarida", "kind": "flower", "flower_type": "daisy", "flower_rgb": (0.96, 0.96, 0.95), "flower_rgb2": (0.96, 0.76, 0.04), "pot_style": "terracotta", "seed": 76},
    {"slug": "lirio", "name": "Lírio", "kind": "flower", "flower_type": "lily", "flower_rgb": (0.96, 0.52, 0.16), "flower_rgb2": (0.86, 0.72, 0.08), "pot_style": "cream", "seed": 77},
    {"slug": "lirio_da_paz", "name": "Lírio-da-paz", "kind": "flower", "flower_type": "lily", "flower_rgb": (0.96, 0.96, 0.94), "flower_rgb2": (0.92, 0.88, 0.62), "leaf_rgb": (0.08, 0.28, 0.08), "pot_style": "white", "seed": 78},
    {"slug": "hortensia", "name": "Hortênsia", "kind": "flower", "flower_type": "umbel", "flower_rgb": (0.42, 0.62, 0.94), "leaf_rgb": (0.14, 0.36, 0.12), "pot_style": "cream", "seed": 79},
    {"slug": "begonia", "name": "Begônia", "kind": "flower", "flower_type": "mound", "flower_rgb": (0.90, 0.14, 0.26), "leaf_rgb": (0.12, 0.30, 0.10), "pot_style": "terracotta", "seed": 80},
    {"slug": "geranio", "name": "Gerânio", "kind": "flower", "flower_type": "mound", "flower_rgb": (0.88, 0.08, 0.12), "leaf_rgb": (0.14, 0.36, 0.11), "pot_style": "terracotta", "seed": 81},
    {"slug": "petunia", "name": "Petúnia", "kind": "flower", "flower_type": "mound", "flower_rgb": (0.64, 0.16, 0.74), "flower_rgb2": (0.96, 0.92, 0.98), "pot_style": "cream", "seed": 82},
    {"slug": "onze_horas", "name": "Onze-horas", "kind": "flower", "flower_type": "mound", "flower_rgb": (0.96, 0.20, 0.56), "flower_rgb2": (0.98, 0.76, 0.08), "pot_style": "terracotta", "seed": 83},
    {"slug": "cravina", "name": "Cravina", "kind": "flower", "flower_type": "mound", "flower_rgb": (0.88, 0.16, 0.38), "flower_rgb2": (0.96, 0.88, 0.92), "pot_style": "cream", "seed": 84},
    {"slug": "vinca", "name": "Vinca", "kind": "flower", "flower_type": "mound", "flower_rgb": (0.92, 0.36, 0.66), "flower_rgb2": (0.72, 0.06, 0.28), "pot_style": "terracotta", "seed": 85},
    {"slug": "amor_perfeito", "name": "Amor-perfeito", "kind": "flower", "flower_type": "mound", "flower_rgb": (0.36, 0.12, 0.66), "flower_rgb2": (0.98, 0.80, 0.06), "pot_style": "cream", "seed": 86},
    {"slug": "heliconia", "name": "Helicônia", "kind": "flower", "flower_type": "spike", "flower_rgb": (0.92, 0.22, 0.04), "leaf_rgb": (0.11, 0.36, 0.10), "pot_style": "concrete", "seed": 87},
    {"slug": "alpinia", "name": "Alpínia", "kind": "flower", "flower_type": "spike", "flower_rgb": (0.82, 0.06, 0.16), "leaf_rgb": (0.10, 0.34, 0.10), "pot_style": "concrete", "seed": 88},

    # =========================================================================
    # 5. SUCULENTAS E CACTOS (14 novos)
    # =========================================================================
    {"slug": "agave", "name": "Agave", "kind": "succulent", "succ_type": "agave", "body_rgb": (0.28, 0.46, 0.42), "pot_style": "concrete", "seed": 91},
    {"slug": "echeveria", "name": "Echeveria", "kind": "succulent", "succ_type": "rosette", "body_rgb": (0.34, 0.52, 0.44), "pot_style": "terracotta", "seed": 92},
    {"slug": "babosa", "name": "Babosa", "kind": "succulent", "succ_type": "agave", "body_rgb": (0.24, 0.48, 0.24), "pot_style": "terracotta", "seed": 93},
    {"slug": "planta_jade", "name": "Planta-jade", "kind": "succulent", "succ_type": "jade", "body_rgb": (0.18, 0.44, 0.18), "pot_style": "cream", "seed": 94},
    {"slug": "espada_de_sao_jorge", "name": "Espada-de-são-jorge", "kind": "succulent", "succ_type": "sword", "body_rgb": (0.16, 0.38, 0.16), "pot_style": "concrete", "seed": 95},
    {"slug": "cacto_mandacaru", "name": "Cacto-mandacaru", "kind": "succulent", "succ_type": "columnar", "body_rgb": (0.18, 0.40, 0.18), "pot_style": "terracotta", "seed": 96},
    {"slug": "cacto_candelabro", "name": "Cacto-candelabro", "kind": "succulent", "succ_type": "candelabro", "body_rgb": (0.16, 0.38, 0.16), "pot_style": "concrete", "seed": 97},
    {"slug": "cacto_ourico", "name": "Cacto-ouriço", "kind": "succulent", "succ_type": "barrel", "body_rgb": (0.20, 0.42, 0.18), "accent_rgb": (0.94, 0.78, 0.14), "pot_style": "terracotta", "seed": 98},
    {"slug": "coroa_de_cristo", "name": "Coroa-de-cristo", "kind": "succulent", "succ_type": "jade", "body_rgb": (0.16, 0.34, 0.14), "accent_rgb": (0.88, 0.08, 0.12), "pot_style": "terracotta", "seed": 99},
    {"slug": "sedum", "name": "Sedum", "kind": "succulent", "succ_type": "jade", "body_rgb": (0.44, 0.58, 0.24), "pot_style": "cream", "seed": 100},
    {"slug": "kalanchoe", "name": "Kalanchoe", "kind": "succulent", "succ_type": "jade", "body_rgb": (0.16, 0.38, 0.14), "accent_rgb": (0.96, 0.34, 0.12), "pot_style": "white", "seed": 101},
    {"slug": "rabo_de_burro", "name": "Rabo-de-burro", "kind": "succulent", "succ_type": "trailing", "body_rgb": (0.36, 0.54, 0.44), "seed": 102},
    {"slug": "colar_de_perolas", "name": "Colar-de-pérolas", "kind": "succulent", "succ_type": "trailing", "body_rgb": (0.24, 0.48, 0.18), "accent_rgb": (0.24, 0.48, 0.18), "seed": 103},
    {"slug": "rosa_de_pedra", "name": "Rosa-de-pedra", "kind": "succulent", "succ_type": "rosette", "body_rgb": (0.42, 0.50, 0.46), "pot_style": "cream", "seed": 104},

    # =========================================================================
    # 6. FORRAÇÕES E GRAMÍNEAS (14 novas)
    # =========================================================================
    {"slug": "grama_esmeralda", "name": "Grama-esmeralda", "kind": "grass", "grass_type": "turf", "leaf_rgb": (0.14, 0.44, 0.10), "seed": 111},
    {"slug": "grama_amendoim", "name": "Grama-amendoim", "kind": "grass", "grass_type": "turf", "leaf_rgb": (0.16, 0.42, 0.12), "flower_rgb": (0.96, 0.78, 0.04), "seed": 112},
    {"slug": "grama_preta", "name": "Grama-preta", "kind": "grass", "grass_type": "clumping", "leaf_rgb": (0.04, 0.14, 0.05), "blade_len": 0.28, "seed": 113},
    {"slug": "liriope", "name": "Liríope", "kind": "grass", "grass_type": "clumping", "leaf_rgb": (0.10, 0.34, 0.10), "flower_rgb": (0.50, 0.22, 0.76), "blade_len": 0.38, "plume_height": 0.48, "seed": 114},
    {"slug": "moreia", "name": "Moréia", "kind": "grass", "grass_type": "clumping", "leaf_rgb": (0.14, 0.38, 0.12), "flower_rgb": (0.95, 0.95, 0.92), "blade_len": 0.56, "plume_height": 0.68, "seed": 115},
    {"slug": "dichondra", "name": "Dichondra", "kind": "grass", "grass_type": "turf", "leaf_rgb": (0.22, 0.48, 0.18), "seed": 116},
    {"slug": "amendoim_rasteiro", "name": "Amendoim-rasteiro", "kind": "grass", "grass_type": "turf", "leaf_rgb": (0.18, 0.44, 0.13), "flower_rgb": (0.98, 0.80, 0.06), "seed": 117},
    {"slug": "lambari_roxo", "name": "Lambari-roxo", "kind": "grass", "grass_type": "turf", "leaf_rgb": (0.36, 0.14, 0.34), "seed": 118},
    {"slug": "trapoeraba_roxa", "name": "Trapoeraba-roxa", "kind": "grass", "grass_type": "turf", "leaf_rgb": (0.30, 0.09, 0.32), "flower_rgb": (0.86, 0.42, 0.74), "seed": 119},
    {"slug": "dinheiro_em_penca", "name": "Dinheiro-em-penca", "kind": "grass", "grass_type": "turf", "leaf_rgb": (0.28, 0.54, 0.18), "seed": 120},
    {"slug": "capim_do_texas", "name": "Capim-do-texas", "kind": "grass", "grass_type": "plume", "leaf_rgb": (0.42, 0.14, 0.18), "plume_rgb": (0.58, 0.24, 0.30), "blade_len": 0.72, "plume_height": 1.15, "seed": 121},
    {"slug": "capim_dos_pampas", "name": "Capim-dos-pampas", "kind": "grass", "grass_type": "plume", "leaf_rgb": (0.22, 0.38, 0.16), "plume_rgb": (0.90, 0.86, 0.78), "blade_len": 0.85, "plume_height": 1.55, "seed": 122},
    {"slug": "capim_rabo_de_gato", "name": "Capim-rabo-de-gato", "kind": "grass", "grass_type": "plume", "leaf_rgb": (0.18, 0.40, 0.14), "plume_rgb": (0.84, 0.78, 0.66), "blade_len": 0.62, "plume_height": 0.96, "seed": 123},
    {"slug": "grama_sao_carlos", "name": "Grama-são-carlos", "kind": "grass", "grass_type": "turf", "leaf_rgb": (0.18, 0.48, 0.14), "seed": 124},

    # =========================================================================
    # 7. TREPADEIRAS E PLANTAS PENDENTES (12 novas)
    # =========================================================================
    {"slug": "jasmim_estrela", "name": "Jasmim-estrela", "kind": "climber", "climb_type": "trellis", "leaf_rgb": (0.10, 0.32, 0.10), "flower_rgb": (0.96, 0.96, 0.95), "seed": 131},
    {"slug": "jade_vermelha", "name": "Jade-vermelha", "kind": "climber", "climb_type": "trellis", "leaf_rgb": (0.11, 0.34, 0.10), "flower_rgb": (0.86, 0.08, 0.10), "seed": 132},
    {"slug": "sete_leguas", "name": "Sete-léguas", "kind": "climber", "climb_type": "trellis", "leaf_rgb": (0.12, 0.34, 0.10), "flower_rgb": (0.90, 0.46, 0.66), "seed": 133},
    {"slug": "alamanda", "name": "Alamanda", "kind": "climber", "climb_type": "trellis", "leaf_rgb": (0.12, 0.36, 0.10), "flower_rgb": (0.98, 0.78, 0.04), "seed": 134},
    {"slug": "tumbergia", "name": "Tumbérgia", "kind": "climber", "climb_type": "trellis", "leaf_rgb": (0.12, 0.35, 0.10), "flower_rgb": (0.44, 0.48, 0.90), "seed": 135},
    {"slug": "dipladenia", "name": "Dipladênia", "kind": "climber", "climb_type": "trellis", "leaf_rgb": (0.09, 0.30, 0.09), "flower_rgb": (0.92, 0.14, 0.46), "seed": 136},
    {"slug": "primavera_trepadeira", "name": "Primavera-trepadeira", "kind": "climber", "climb_type": "trellis", "leaf_rgb": (0.12, 0.32, 0.10), "flower_rgb": (0.84, 0.06, 0.50), "seed": 137},
    {"slug": "hera", "name": "Hera", "kind": "climber", "climb_type": "trellis", "leaf_rgb": (0.08, 0.28, 0.08), "seed": 138},
    {"slug": "jiboia_pendente", "name": "Jiboia-pendente", "kind": "climber", "climb_type": "hanging", "leaf_rgb": (0.20, 0.46, 0.14), "n_fronds": 24, "frond_len": 0.58, "frond_wid": 0.095, "seed": 139},
    {"slug": "samambaia", "name": "Samambaia", "kind": "climber", "climb_type": "hanging", "leaf_rgb": (0.14, 0.42, 0.11), "n_fronds": 32, "frond_len": 0.62, "frond_wid": 0.090, "seed": 140},
    {"slug": "renda_portuguesa", "name": "Renda-portuguesa", "kind": "climber", "climb_type": "hanging", "leaf_rgb": (0.18, 0.46, 0.14), "n_fronds": 30, "frond_len": 0.50, "frond_wid": 0.11, "seed": 141},
    {"slug": "aspargo_pendente", "name": "Aspargo-pendente", "kind": "climber", "climb_type": "hanging", "leaf_rgb": (0.24, 0.50, 0.16), "n_fronds": 34, "frond_len": 0.58, "frond_wid": 0.055, "seed": 142},
]
