# -*- coding: utf-8 -*-
# Ajouts du 06/12/2026 au catalogue : tout ce qui manquait pour construire et décorer (escaliers, dalles, murets,
# portes, barrières, vitres teintées, tapis, lits, bannières, bougies, cuivre oxydé, coraux, blocs de travail,
# fusées, etc.). Appelé à la fin de catalogue.py.
#
# Prix : un objet fabriqué prend le coût exact de ses ingrédients (la recette la moins chère de la 26.1, ou la
# découpe à la scie à pierre), calculé ici une fois pour toutes. Il ne peut donc jamais rapporter plus que ses
# ingrédients (règle de coherence.py). Les objets naturels (coraux, sculk, champignons géants...) ont un prix fixé.
# Restent hors catalogue : armes, armures, outils, œufs d'apparition, blocs de créatif, minerais, tessons, gabarits,
# disques, potions, boîtes de Shulker, balise, conduit, élytres (règle du serveur : pas d'arme ni d'armure, et pas
# de raccourci vers la fin de jeu).
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
AUTO = None
SOLDE = 1.0   # exactement le coût des ingrédients : avec 0,95, les recettes circulaires (dalle et bloc sculpté) faisaient fondre les prix


def ajouter(ITEMS, CUISSON, COULEURS, BOIS, NETHER_BOIS):
    D = json.load(open(os.path.join(HERE, "donnees_26.1.json"), encoding="utf-8"))
    from donnees_262 import ITEMS_262
    NOMS = set(D["items"]) | set(ITEMS_262)
    prix = {r[0]: r[2] for c in ITEMS for r in ITEMS[c]}
    nom_de = {r[0]: r[1] for c in ITEMS for r in ITEMS[c]}
    vol_de = {r[0]: r[3] for c in ITEMS for r in ITEMS[c]}
    AJ = []          # (cat, id, nom, prix ou AUTO, volume, métier)
    REC_SUP = []     # recettes absentes des données (sac teint, cuivre vieilli ou ciré) : (résultat, nombre, ingrédients)
    COUPE = []       # découpe à la scie à pierre : (résultat, nombre, ingrédient)

    def A(cat, iid, nom, p=AUTO, vol=512, mj=""):
        if iid in NOMS and iid not in prix and iid not in {a[1] for a in AJ}:
            AJ.append([cat, iid, nom, p, vol, mj])

    low = lambda s: s[0].lower() + s[1:]

    # ------------------------------------------------ 1 Pierres et 9 Nether : escaliers, dalles, murets
    # (préfixe de l'id, bloc de base, catégorie, avec muret)
    PIERRES = [("cobblestone", "cobblestone", 1, True), ("mossy_cobblestone", "mossy_cobblestone", 1, True),
               ("stone", "stone", 1, False), ("smooth_stone", "smooth_stone", 1, False),
               ("stone_brick", "stone_bricks", 1, True), ("mossy_stone_brick", "mossy_stone_bricks", 1, True),
               ("granite", "granite", 1, True), ("polished_granite", "polished_granite", 1, False),
               ("diorite", "diorite", 1, True), ("polished_diorite", "polished_diorite", 1, False),
               ("andesite", "andesite", 1, True), ("polished_andesite", "polished_andesite", 1, False),
               ("cobbled_deepslate", "cobbled_deepslate", 1, True), ("polished_deepslate", "polished_deepslate", 1, True),
               ("deepslate_brick", "deepslate_bricks", 1, True), ("deepslate_tile", "deepslate_tiles", 1, True),
               ("tuff", "tuff", 1, True), ("polished_tuff", "polished_tuff", 1, True), ("tuff_brick", "tuff_bricks", 1, True),
               ("sandstone", "sandstone", 1, True), ("smooth_sandstone", "smooth_sandstone", 1, False),
               ("cut_sandstone", "cut_sandstone", 1, False), ("red_sandstone", "red_sandstone", 1, True),
               ("smooth_red_sandstone", "smooth_red_sandstone", 1, False), ("cut_red_sandstone", "cut_red_sandstone", 1, False),
               ("brick", "bricks", 1, True), ("mud_brick", "mud_bricks", 1, True),
               ("prismarine", "prismarine", 1, True), ("prismarine_brick", "prismarine_bricks", 1, False),
               ("dark_prismarine", "dark_prismarine", 1, False),
               ("nether_brick", "nether_bricks", 9, True), ("red_nether_brick", "red_nether_bricks", 9, True),
               ("blackstone", "blackstone", 9, True), ("polished_blackstone", "polished_blackstone", 9, True),
               ("polished_blackstone_brick", "polished_blackstone_bricks", 9, True),
               ("quartz", "quartz_block", 9, False), ("smooth_quartz", "smooth_quartz", 9, False),
               ("purpur", "purpur_block", 9, False), ("end_stone_brick", "end_stone_bricks", 9, True)]
    for pre, base, cat, mur in PIERRES:
        nb = low(nom_de[base])
        mj = next((r[4] for r in ITEMS[cat] if r[0] == base), "")
        v = vol_de[base]
        A(cat, f"{pre}_stairs", f"Escalier en {nb}", vol=v, mj=mj); COUPE.append((f"{pre}_stairs", 1, base))
        A(cat, f"{pre}_slab", f"Dalle en {nb}", vol=v * 2, mj=mj); COUPE.append((f"{pre}_slab", 2, base))
        if mur:
            A(cat, f"{pre}_wall", f"Muret en {nb}", vol=v, mj=mj); COUPE.append((f"{pre}_wall", 1, base))
    for iid, nom, base in [("chiseled_tuff", "Tuf sculpté", "tuff"), ("chiseled_tuff_bricks", "Briques de tuf sculptées", "tuff"),
                           ("chiseled_red_sandstone", "Grès rouge sculpté", "red_sandstone")]:
        A(1, iid, nom); COUPE.append((iid, 1, base))
    for iid, nom, base in [("cracked_deepslate_bricks", "Briques d'ardoise craquelées", "deepslate_bricks"),
                           ("cracked_deepslate_tiles", "Carreaux d'ardoise craquelés", "deepslate_tiles")]:
        A(1, iid, nom); CUISSON.append((iid, base))
    for iid, nom, base in [("chiseled_nether_bricks", "Briques du Nether sculptées", "nether_bricks"),
                           ("chiseled_polished_blackstone", "Roche noire polie sculptée", "blackstone"),
                           ("chiseled_quartz_block", "Bloc de quartz sculpté", "quartz_block")]:
        A(9, iid, nom); COUPE.append((iid, 1, base))
    A(9, "cracked_nether_bricks", "Briques du Nether craquelées"); CUISSON.append(("cracked_nether_bricks", "nether_bricks"))
    A(9, "cracked_polished_blackstone_bricks", "Briques de roche noire craquelées"); CUISSON.append(("cracked_polished_blackstone_bricks", "polished_blackstone_bricks"))
    A(9, "nether_brick_fence", "Barrière en briques du Nether")
    A(9, "polished_blackstone_button", "Bouton en roche noire polie")
    A(9, "polished_blackstone_pressure_plate", "Plaque de pression en roche noire polie")
    A(9, "end_rod", "Barre de l'End", vol=128)
    A(9, "respawn_anchor", "Ancre de réapparition", vol=16)
    A(9, "ochre_froglight", "Grenoblin ocre", 6.0, 128, "x")
    A(9, "verdant_froglight", "Grenoblin verdoyant", 6.0, 128, "x")
    A(9, "pearlescent_froglight", "Grenoblin perle", 6.0, 128, "x")
    A(9, "crimson_nylium", "Nylium carmin", 0.30, 512, "m")
    A(9, "warped_nylium", "Nylium biscornu", 0.30, 512, "m")
    A(1, "stone_button", "Bouton en pierre")
    A(1, "stone_pressure_plate", "Plaque de pression en pierre")

    # ------------------------------------------------ 2 Terre et glace
    A(2, "snow", "Couche de neige", vol=1024)
    A(2, "moss_carpet", "Tapis de mousse", vol=1024)
    A(2, "pale_moss_block", "Bloc de mousse pâle", 0.15, 1024)
    A(2, "pale_moss_carpet", "Tapis de mousse pâle", vol=1024)
    A(2, "mangrove_roots", "Racines de palétuvier", 0.20, 512, "b")
    A(2, "muddy_mangrove_roots", "Racines de palétuvier boueuses", 0.25, 512, "b")
    A(2, "sculk", "Sculk", 0.40, 512, "x")
    A(2, "sculk_vein", "Veine de sculk", 0.15, 512, "x")
    A(2, "honeycomb_block", "Bloc de rayon de miel", vol=256, mj="e")

    # ------------------------------------------------ 16 Fleurs et plantes
    for iid, nom, p in [("torchflower", "Torchiflore", 1.5), ("torchflower_seeds", "Graines de torchiflore", 1.0),
                        ("pitcher_plant", "Sarracénie", 1.5), ("pitcher_pod", "Gousse de sarracénie", 1.0),
                        ("wither_rose", "Rose de Wither", 2.0), ("open_eyeblossom", "Œilfleur ouverte", 0.40),
                        ("closed_eyeblossom", "Œilfleur fermée", 0.40), ("large_fern", "Grande fougère", 0.08),
                        ("tall_grass", "Hautes herbes", 0.05), ("seagrass", "Herbe marine", 0.05),
                        ("big_dripleaf", "Grande foliogoutte", 0.40), ("small_dripleaf", "Petite foliogoutte", 0.40),
                        ("hanging_roots", "Racines suspendues", 0.10), ("pale_hanging_moss", "Mousse pâle suspendue", 0.10),
                        ("twisting_vines", "Lianes tordues", 0.15), ("weeping_vines", "Lianes pleureuses", 0.15),
                        ("crimson_roots", "Racines carmin", 0.10), ("warped_roots", "Racines biscornues", 0.10),
                        ("nether_sprouts", "Pousses du Nether", 0.10), ("chorus_flower", "Fleur de chorus", 2.0),
                        ("azalea_leaves", "Feuilles d'azalée", 0.10), ("flowering_azalea", "Azalée fleurie", 0.40),
                        ("flowering_azalea_leaves", "Feuilles d'azalée fleuries", 0.15), ("bush", "Buisson", 0.05),
                        ("short_dry_grass", "Herbe sèche", 0.03), ("tall_dry_grass", "Hautes herbes sèches", 0.05),
                        ("brown_mushroom_block", "Bloc de champignon brun", 0.30), ("red_mushroom_block", "Bloc de champignon rouge", 0.30),
                        ("mushroom_stem", "Pied de champignon", 0.30)]:
        A(16, iid, nom, p, 512, "f" if "flower" in iid or "seeds" in iid or "pitcher" in iid else "")

    # ------------------------------------------------ 3 Bûches : bois (six faces) et bois écorcé
    for ess, nom, *_ in BOIS:
        de = ("d’" if nom[0] in "aeiouéè" else "de ") + nom
        A(3, f"{ess}_wood", f"Bois {de}", vol=1024, mj="b")
        A(3, f"stripped_{ess}_wood", f"Bois écorcé {de}", vol=1024, mj="b")
    for ess, nom, *_ in NETHER_BOIS:
        fem = nom + ("e" if nom == "biscornu" else "")
        A(3, f"{ess}_hyphae", f"Hyphes {fem}s" if fem.endswith("e") else f"Hyphes {nom}", vol=1024, mj="b")
        A(3, f"stripped_{ess}_hyphae", f"Hyphes {fem}s écorcées" if fem.endswith("e") else f"Hyphes {nom} écorcées", vol=1024, mj="b")
    A(3, "bamboo_mosaic", "Mosaïque de bambou", vol=1024, mj="b")

    # ------------------------------------------------ 4 Planches : tout ce qui se fabrique en bois
    ESS = [(e, n) for e, n, *_ in BOIS] + [(e, n) for e, n, *_ in NETHER_BOIS] + [("bamboo", "bambou")]
    for ess, nom in ESS:
        en = f"en {nom}"
        A(4, f"{ess}_stairs", f"Escalier {en}", vol=1024, mj="b")
        A(4, f"{ess}_slab", f"Dalle {en}", vol=2048, mj="b")
        A(4, f"{ess}_fence", f"Barrière {en}", vol=1024, mj="b")
        A(4, f"{ess}_fence_gate", f"Portillon {en}", vol=512, mj="b")
        A(4, f"{ess}_door", f"Porte {en}", vol=512, mj="b")
        A(4, f"{ess}_trapdoor", f"Trappe {en}", vol=512, mj="b")
        A(4, f"{ess}_sign", f"Pancarte {en}", vol=512, mj="b")
        A(4, f"{ess}_hanging_sign", f"Pancarte suspendue {en}", vol=256, mj="b")
        A(4, f"{ess}_button", f"Bouton {en}", vol=512, mj="b")
        A(4, f"{ess}_pressure_plate", f"Plaque de pression {en}", vol=512, mj="b")
        if ess == "bamboo":
            A(4, "bamboo_raft", "Radeau en bambou", vol=64, mj="b")
        elif ess not in ("crimson", "warped"):
            A(4, f"{ess}_boat", f"Bateau {en}", vol=64, mj="b")
    A(4, "bowl", "Bol", vol=512)

    # ------------------------------------------------ 5 Laines : tapis, lits, bannières, bougies
    A(5, "candle", "Bougie", vol=256)
    for c, m, f, d in COULEURS:
        A(5, f"{c}_carpet", f"Tapis {m}", vol=1024, mj="e")
        A(5, f"{c}_bed", f"Lit {m}", vol=128)
        A(5, f"{c}_banner", f"Bannière {f}", vol=128)
        A(5, f"{c}_candle", f"Bougie {f}", vol=256)

    # ------------------------------------------------ 6 Béton en poudre
    for c, m, f, d in COULEURS:
        A(6, f"{c}_concrete_powder", f"Béton en poudre {m}", vol=1024)

    # ------------------------------------------------ 7 Verre : vitres teintées, verre fumé
    for c, m, f, d in COULEURS:
        A(7, f"{c}_stained_glass_pane", f"Vitre teintée {f}", vol=2048)
    A(7, "tinted_glass", "Verre fumé", vol=256)
    A(7, "glass_bottle", "Fiole vide", vol=512)

    # ------------------------------------------------ 8 Métaux : cuivre oxydé et objets en cuivre et en fer
    A(8, "charcoal", "Charbon de bois", prix["coal"], 1024, "b")
    OX = [("", "", ""), ("exposed_", " exposé", " exposée"), ("weathered_", " érodé", " érodée"), ("oxidized_", " oxydé", " oxydée")]
    A(8, "chiseled_copper", "Cuivre sculpté")
    A(8, "copper_grate", "Grille en cuivre"); COUPE.append(("copper_grate", 4, "copper_block"))
    A(8, "copper_bulb", "Ampoule en cuivre", vol=128)
    A(8, "copper_door", "Porte en cuivre", vol=256)
    A(8, "copper_trapdoor", "Trappe en cuivre", vol=256)
    A(8, "cut_copper_stairs", "Escalier en cuivre taillé"); COUPE.append(("cut_copper_stairs", 4, "copper_block"))
    A(8, "cut_copper_slab", "Dalle en cuivre taillé"); COUPE.append(("cut_copper_slab", 8, "copper_block"))
    for pre, m, f in OX[1:]:
        # le cuivre s'oxyde tout seul : même prix que le cuivre neuf (pas de gain à le laisser vieillir)
        A(8, f"{pre}copper", f"Bloc de cuivre{m}", prix["copper_block"], 512, "m")
        A(8, f"{pre}cut_copper", f"Cuivre taillé{m}", AUTO, 512)
        A(8, f"{pre}chiseled_copper", f"Cuivre sculpté{m}", AUTO, 512)
        A(8, f"{pre}copper_grate", f"Grille en cuivre{f}", AUTO, 512)
        A(8, f"{pre}cut_copper_stairs", f"Escalier en cuivre taillé{m}", AUTO, 512)
        A(8, f"{pre}cut_copper_slab", f"Dalle en cuivre taillé{m}", AUTO, 512)
    A(8, "copper_bars", "Barreaux en cuivre", vol=512)
    A(8, "copper_chain", "Chaîne en cuivre", vol=512)
    A(8, "copper_lantern", "Lanterne en cuivre", vol=256)
    A(8, "copper_torch", "Torche en cuivre", vol=512)
    A(8, "iron_door", "Porte en fer", vol=128)
    A(8, "iron_trapdoor", "Trappe en fer", vol=128)
    A(8, "heavy_weighted_pressure_plate", "Plaque de pression lourde", vol=128)
    A(8, "light_weighted_pressure_plate", "Plaque de pression légère", vol=128)

    # ------------------------------------------------ 12 Pêche : coraux et herbes marines
    CO = [("tube", "tubulaire"), ("brain", "cerveau"), ("bubble", "bulle"), ("fire", "de feu"), ("horn", "corne")]
    for c, n in CO:
        nn = n if n.startswith("de ") else n
        A(12, f"{c}_coral", f"Corail {nn}", 1.0, 256, "p")
        A(12, f"{c}_coral_fan", f"Gorgone {nn}", 1.0, 256, "p")
        A(12, f"{c}_coral_block", f"Bloc de corail {nn}", 2.0, 256, "p")
        A(12, f"dead_{c}_coral_block", f"Bloc de corail {nn} mort", 0.30, 512, "p")

    # ------------------------------------------------ 13 Cuisine
    A(13, "beetroot_soup", "Soupe de betterave", vol=128, mj="f")
    A(13, "rabbit_stew", "Ragoût de lapin", vol=128, mj="e")
    # le gâteau rend ses trois seaux : prix sur le sucre, l'œuf et le blé seulement
    A(13, "cake", "Gâteau", round(SOLDE * (2 * prix["sugar"] + prix["egg"] + 3 * prix["wheat"]), 2), 64, "f")

    # ------------------------------------------------ 14 Utilitaires
    for iid, nom, vol in [
            ("firework_rocket", "Fusée", 512),
            ("smoker", "Fumoir", 64), ("blast_furnace", "Haut fourneau", 64), ("stonecutter", "Tailleur de pierre", 64),
            ("loom", "Métier à tisser", 64), ("cartography_table", "Table de cartographie", 64),
            ("fletching_table", "Table d'archerie", 64), ("smithing_table", "Table de forgeron", 64),
            ("grindstone", "Meule", 64), ("composter", "Composteur", 64), ("beehive", "Ruche", 64), ("lectern", "Pupitre", 64),
            ("jukebox", "Juke-box", 32), ("note_block", "Bloc musical", 128), ("target", "Cible", 128),
            ("daylight_detector", "Capteur de lumière", 128), ("tripwire_hook", "Crochet", 256), ("trapped_chest", "Coffre piégé", 128),
            ("ender_chest", "Coffre de l'End", 32), ("crafter", "Fabricateur", 64), ("chiseled_bookshelf", "Bibliothèque sculptée", 64),
            ("decorated_pot", "Pot décoré", 128), ("brewing_stand", "Alambic", 32), ("enchanting_table", "Table d'enchantement", 8),
            ("armor_stand", "Support d'armure", 64), ("painting", "Tableau", 128), ("glow_item_frame", "Cadre lumineux", 128),
            ("bundle", "Sac", 64), ("compass", "Boussole", 64), ("clock", "Horloge", 64), ("spyglass", "Longue-vue", 32),
            ("map", "Carte vierge", 128), ("brush", "Pinceau", 64), ("writable_book", "Livre et plume", 64),
            ("detector_rail", "Rail détecteur", 256), ("activator_rail", "Rail déclencheur", 256),
            ("chest_minecart", "Wagonnet à coffre", 64), ("hopper_minecart", "Wagonnet à entonnoir", 64),
            ("furnace_minecart", "Wagonnet à fourneau", 64), ("flint_and_steel", "Briquet", 64),
            ("carrot_on_a_stick", "Carotte sur un bâton", 32), ("warped_fungus_on_a_stick", "Champignon biscornu sur un bâton", 32),
            ("soul_campfire", "Feu de camp des âmes", 128), ("lodestone", "Magnétite", 16)]:
        A(14, iid, nom, AUTO, vol)
    # recette spéciale (absente des données) : poudre à canon et une teinture
    A(14, "firework_star", "Étoile de feu d'artifice", round(SOLDE * (prix["gunpowder"] + prix["white_dye"]), 2), 256)
    # seaux remplis : le prix du seau (eau, lait) ou à peine plus (lave), pour ne rien gagner à les remplir
    A(14, "water_bucket", "Seau d'eau", prix["bucket"], 64)
    A(14, "milk_bucket", "Seau de lait", prix["bucket"], 64, "e")
    A(14, "lava_bucket", "Seau de lave", round(prix["bucket"] + 0.4, 2), 64, "m")

    # ------------------------------------------------ 08/12/2026 : soufre et cinabre (26.2), et ce qui manquait encore
    # Soufre et cinabre : naturels (grottes de soufre), prix fixés comme le tuf et la calcite ; les variantes à la scie
    # à pierre (1 pour 1, dalle 2 pour 1). Le soufre puissant vaut 9 soufres, le pic de soufre un quart (4 pics = 1 soufre).
    for base, nom, nb, p in (("sulfur", "Soufre", "soufre", 0.16), ("cinnabar", "Cinabre", "cinabre", 0.20)):
        A(1, base, nom, p, 2048, "m")
        for pre, n_m, n_de, src in ((base, nom, nb, base), (f"polished_{base}", f"{nom} poli", f"{nb} poli", f"polished_{base}"),
                                    (f"{base}_brick", f"Briques de {nb}", f"briques de {nb}", f"{base}_bricks")):
            if pre != base:
                A(1, src, n_m); COUPE.append((src, 1, base))
            A(1, f"{pre}_stairs", f"Escalier en {n_de}"); COUPE.append((f"{pre}_stairs", 1, src))
            A(1, f"{pre}_slab", f"Dalle en {n_de}", vol=1024); COUPE.append((f"{pre}_slab", 2, src))
            A(1, f"{pre}_wall", f"Muret en {n_de}"); COUPE.append((f"{pre}_wall", 1, src))
        A(1, f"chiseled_{base}", f"{nom} sculpté"); COUPE.append((f"chiseled_{base}", 1, base))
    A(1, "potent_sulfur", "Soufre puissant", round(9 * 0.16, 2), 256, "m")
    A(1, "sulfur_spike", "Pic de soufre", 0.04, 1024, "m")
    # résine (jardin pâle) : la boule se ramasse sur le cœur de grinceur, la brique se cuit
    A(1, "resin_clump", "Boule de résine", 0.30, 1024, "b")
    A(1, "resin_block", "Bloc de résine", vol=256)
    A(1, "resin_brick", "Brique de résine"); CUISSON.append(("resin_brick", "resin_clump"))
    A(1, "resin_bricks", "Briques de résine")
    A(1, "resin_brick_stairs", "Escalier en briques de résine"); COUPE.append(("resin_brick_stairs", 1, "resin_bricks"))
    A(1, "resin_brick_slab", "Dalle en briques de résine", vol=1024); COUPE.append(("resin_brick_slab", 2, "resin_bricks"))
    A(1, "resin_brick_wall", "Muret en briques de résine"); COUPE.append(("resin_brick_wall", 1, "resin_bricks"))
    A(1, "chiseled_resin_bricks", "Briques de résine sculptées"); COUPE.append(("chiseled_resin_bricks", 1, "resin_bricks"))
    A(1, "amethyst_cluster", "Amas d'améthyste", 2.0, 256, "m")
    A(1, "large_amethyst_bud", "Grand bourgeon d'améthyste", 1.5, 256, "m")
    A(1, "medium_amethyst_bud", "Bourgeon d'améthyste moyen", 1.2, 256, "m")
    A(1, "small_amethyst_bud", "Petit bourgeon d'améthyste", 1.0, 256, "m")
    A(4, "bamboo_mosaic_stairs", "Escalier en mosaïque de bambou")
    A(4, "bamboo_mosaic_slab", "Dalle en mosaïque de bambou", vol=1024)
    A(4, "creaking_heart", "Cœur de grinceur", 6.0, 64, "b")
    A(2, "sculk_sensor", "Capteur de sculk", 3.0, 128, "x")
    A(2, "calibrated_sculk_sensor", "Capteur de sculk calibré", vol=128)
    A(2, "sculk_catalyst", "Catalyseur de sculk", 10.0, 64, "x")
    A(2, "sculk_shrieker", "Hurleur de sculk", 8.0, 64, "x")
    A(9, "dried_ghast", "Ghast desséché", 30.0, 16, "x")
    A(16, "golden_dandelion", "Pissenlit doré", vol=128)
    A(10, "bee_nest", "Nid d'abeilles", 4.0, 64, "e")
    A(10, "glistering_melon_slice", "Tranche de pastèque scintillante", vol=256)
    A(12, "turtle_egg", "Œuf de tortue", 5.0, 64, "p")
    for c, n in CO:
        A(12, f"dead_{c}_coral", f"Corail {n} mort", 0.30, 512, "p")
        A(12, f"dead_{c}_coral_fan", f"Gorgone {n} morte", 0.30, 512, "p")
    # seaux de poisson : le seau plus le poisson (on ne gagne rien à les remplir)
    for iid, nom, poisson, px in (("cod_bucket", "Seau de morue", "cod", None), ("salmon_bucket", "Seau de saumon", "salmon", None),
                                  ("tropical_fish_bucket", "Seau de poisson tropical", "tropical_fish", None),
                                  ("pufferfish_bucket", "Seau de poisson-globe", "pufferfish", None),
                                  ("axolotl_bucket", "Seau d'axolotl", None, 12.0), ("tadpole_bucket", "Seau de têtard", None, 4.0)):
        A(12, iid, nom, round(prix["bucket"] + (prix[poisson] if poisson else px), 2), 32, "p")
    A(2, "powder_snow_bucket", "Seau de neige poudreuse", round(prix["bucket"] + 4 * prix["snow_block"], 2), 32)
    A(13, "jack_o_lantern", "Citrouille-lanterne", vol=128, mj="f")
    # étagères, bateaux à coffre, harnais (fantôme heureux), sacs de couleur
    for ess, nom, *_ in BOIS:
        de = ("d’" if nom[0] in "aeiouéè" else "de ") + nom
        A(14, f"{ess}_shelf", f"Étagère {de}", vol=64)
        if ess == "bamboo":
            A(14, "bamboo_chest_raft", "Radeau à coffre en bambou", vol=16)
        else:
            A(14, f"{ess}_chest_boat", f"Bateau à coffre {de}", vol=16)
    for ess, nom, *_ in NETHER_BOIS:
        A(14, f"{ess}_shelf", f"Étagère {nom}", vol=64)
    for c, m, f, d in COULEURS:
        A(14, f"{c}_harness", f"Harnais {m}", vol=16)
        A(14, f"{c}_bundle", f"Sac {m}", vol=64); REC_SUP.append((f"{c}_bundle", 1, ["bundle", f"{c}_dye"]))
    A(14, "tnt_minecart", "Wagonnet à TNT", vol=32)
    # cuivre : variantes oxydées (même prix que le neuf), cirées (+ rayon de miel), coffres et statues
    OBJ_CU = [("copper_bars", "Barreaux en cuivre", "m"), ("copper_chain", "Chaîne en cuivre", "f"), ("copper_lantern", "Lanterne en cuivre", "f"),
              ("copper_bulb", "Ampoule en cuivre", "f"), ("copper_door", "Porte en cuivre", "f"), ("copper_trapdoor", "Trappe en cuivre", "f"),
              ("lightning_rod", "Paratonnerre", "m"), ("copper_chest", "Coffre en cuivre", "m")]
    A(8, "copper_chest", "Coffre en cuivre", vol=64)
    for pre, m, f in OX[1:]:
        for iid, nom, g in OBJ_CU:
            A(8, f"{pre}{iid}", nom + (m if g == "m" else f), prix.get(iid) or AUTO, 256)
            REC_SUP.append((f"{pre}{iid}", 1, [iid]))
    FEM = {"Statue", "Grille", "Dalle", "Ampoule", "Porte", "Trappe", "Chaîne", "Lanterne"}
    for pre, m, f in OX:
        A(8, f"{pre}copper_golem_statue", f"Statue de golem de cuivre{f}", 40.0, 16, "m")
        bloc = f"{pre}copper" if pre else "copper_block"
        for iid in [bloc, f"{pre}cut_copper", f"{pre}chiseled_copper", f"{pre}copper_grate", f"{pre}cut_copper_stairs",
                    f"{pre}cut_copper_slab", f"{pre}copper_golem_statue"] + [f"{pre}{x}" for x, *_ in OBJ_CU]:
            nom_b = next((a[2] for a in AJ if a[1] == iid), None) or nom_de.get(iid)
            if nom_b:
                mot = nom_b.split()[0]
                acc = "cirée" if mot in FEM else "cirés" if mot == "Barreaux" else "ciré"
                A(8, f"waxed_{iid}", f"{nom_b} {acc}", AUTO, 256)
                REC_SUP.append((f"waxed_{iid}", 1, [iid, "honeycomb"]))

    # ------------------------------------------------ prix automatiques
    REC = {}
    for res, n, ings in D["recettes"]:
        REC.setdefault(res, []).append((n, ings))
    for res, n, ing in COUPE:
        REC.setdefault(res, []).append((n, [ing]))
    for res, n, ings in REC_SUP:
        REC.setdefault(res, []).append((n, ings))
    for res, ing in CUISSON:
        REC.setdefault(res, []).append((1, [ing, "_fuel"]))
    connus = dict(prix)
    connus["_fuel"] = 0.125
    for a in AJ:
        if a[3] is not AUTO:
            connus[a[1]] = a[3]
    # le cuivre oxydé se fabrique comme le neuf : mêmes recettes, base oxydée
    for pre, m, f in OX[1:]:
        for suf, n, base in [("cut_copper", 4, f"{pre}copper"), ("copper_grate", 4, f"{pre}copper"),
                             ("cut_copper_stairs", 4, f"{pre}copper"), ("cut_copper_slab", 8, f"{pre}copper")]:
            REC.setdefault(f"{pre}{suf}", []).append((n, [base]))
        REC.setdefault(f"{pre}chiseled_copper", []).append((1, [f"{pre}cut_copper"]))
    REC.setdefault("chiseled_copper", []).append((1, ["cut_copper"]))
    for _ in range(12):
        for a in AJ:
            if a[3] is not AUTO:
                continue
            best = None
            for n, ings in REC.get(a[1], []):
                if all(i in connus for i in ings):
                    c = sum(connus[i] for i in ings) / n
                    best = c if best is None else min(best, c)
            if best is not None:
                p = max(0.004, int(best * SOLDE * 1000) / 1000)
                if connus.get(a[1]) != p:
                    connus[a[1]] = p
    manque = [a[1] for a in AJ if a[3] is AUTO and a[1] not in connus]
    assert not manque, f"ajouts sans prix (aucune recette chiffrable) : {manque}"
    for a in AJ:
        p = connus[a[1]] if a[3] is AUTO else a[3]
        ITEMS[a[0]].append((a[1], a[2], p, a[4], a[5]))
    return COUPE, [a[1] for a in AJ]
