# -*- coding: utf-8 -*-
# 26/11/2026 : menus « succès ». Un panneau = un fond de blocs encadré + des icônes dans les cadres de l'écran des
# Progrès, cliquables (clic et infobulle par icône), avec un nom et une info courte sous chaque icône.
# Tout tient dans un seul plain_message : la ligne 0 pose le fond et les icônes (police metiers:arbre, espaces négatifs),
# les lignes suivantes portent les libellés, placés au pixel près avec les espaces de la même police.
# Chaque ligne fait exactement la largeur du panneau : le dialogue centre toutes les lignes de la même façon.
# Une info variable (niveau...) est suivie d'un espace de rattrapage choisi selon sa longueur ($(pK)), calculé par
# le pack qui affiche le panneau avec PAD (nombre de chiffres -> caractère d'espace).
# Exécuté par ref_arbre.py avant l'écriture de la police. Les autres packs lisent sources/panneaux.json.
import json as _json

LARGF = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "larg_police.json"), encoding="utf-8"))


def larg_txt(s, gras=False):
    return sum(LARGF.get(c, 6) + (1 if gras else 0) for c in s)


def snbt(o):
    if isinstance(o, bool):
        return "true" if o else "false"
    if isinstance(o, (int, float)):
        return str(o)
    if isinstance(o, str):
        return '"' + o.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    if isinstance(o, list):
        return "[" + ",".join(snbt(v) for v in o) + "]"
    return "{" + ",".join(f"{k}:{snbt(v)}" for k, v in o.items()) + "}"


_FA = {"font": "metiers:arbre", "color": "white", "shadow_color": 0}
PAN_ETATS = ("on", "off", "dispo", "notif")
PANNEAUX = {}


def _noeud_img(ic, cadre, etat):
    im = _CAD[(cadre, etat in ("on", "notif"))].copy()
    icn = ic if etat in ("on", "notif") else _gris(ic, 6)
    im.alpha_composite(icn, (5, 5))
    if etat in ("dispo", "notif"):
        dd = _Draw.Draw(im)
        dd.rectangle([(20, 1), (24, 5)], fill=(255, 255, 85, 255), outline=(0, 0, 0, 255))
    if im.getpixel((25, 13))[3] == 0:
        im.putpixel((25, 13), (0, 0, 0, 3))
    return im


# ---------------------------------------------------------------- 26/11/2026 : menus en livre à onglets
# Les panneaux des packs (et le menu G) deviennent les pages d'un même livre : couverture sombre, coins en laiton,
# page de parchemin, et une rangée de signets cliquables en haut (un par pack, celui de la page ouverte dépasse).
# Les libellés passent à l'encre (couleurs assombries, sans ombre) pour rester lisibles sur le parchemin.
LIVRE_T = 18   # hauteur de la bande des signets (2 lignes de texte : les libellés descendent de 2 lignes)
LIVRE_ONGLETS = [("item/iron_pickaxe", "Métiers", "trigger metiers set 1", (214, 158, 40)),
                 ("item/emerald", "Commerce", "trigger commerce set 1", (64, 160, 70)),
                 ("item/lead", "Compagnons", "trigger compagnons set 1", (164, 100, 214)),
                 ("item/bone", "Bestiaire", "trigger bestiaire set 1", (190, 46, 46)),
                 ("item/name_tag", "Mon profil", "trigger commerce set 30", (220, 190, 70)),
                 ("item/book", "Guide", "trigger commerce set 31", (170, 170, 176))]
LIVRE_ACTIF = {"metiers": 0, "commerce": 1, "compagnons": 2, "bestiaire": 3, "serveur": None, "marche": 1,
               "ind_accueil": 0, "ind_machines": 1}
# 28/11/2026 : le livre d'Industrie a ses propres marque-pages (un livre à part, ouvert par le Nexus ou par G, Industrie)
LIVRE_ONGLETS_IND = [("item/nether_star", "Mon industrie", "trigger industrie set 1", (230, 180, 50)),
                     ("block/furnace_front_on", "Machines", "trigger industrie set 4", (200, 110, 50)),
                     ("item/emerald", "Halle du Marché", "trigger industrie set 7", (64, 160, 70)),
                     ("item/map", "Tableau de l'île", "trigger industrie set 22", (70, 150, 200)),
                     ("item/name_tag", "Rangs", "trigger industrie set 9", (164, 100, 214)),
                     ("item/book", "Guide", "trigger industrie set 12", (170, 170, 176))]
LIVRE_ONGLETS_PAR = {"ind_accueil": LIVRE_ONGLETS_IND, "ind_machines": LIVRE_ONGLETS_IND}
# rangement des icônes par page : (ligne, cases de la page gauche, cases de la page droite), rien sur la reliure
LIVRE_DISPO = {
    "metiers": [(5, [1, 2, 3], [4, 5, 6]), (11, [7, 8], [9, 10]), (17, [11, 12, 13], [14, 15, 16])],
    "serveur": [(5, [1, 2], [3, 4]), (11, [5, 6], [7, 8]), (17, [], [9])],   # 28/11/2026 : Industrie dans le livre (7e case)
    "ind_accueil": [(5, [1, 2], [3, 4]), (11, [5, 6], [7, 8]), (17, [9, 10], [11, 12])],
    "ind_machines": [(5, [1, 2, 3], [4, 5, 6]), (10, [7, 8, 9], [10, 11, 12]), (15, [13, 14, 15], [16, 17])],
    "commerce": [(5, [1, 2], [3, 4]), (11, [5], [6])],
    "compagnons": [(5, [1, 2], [3, 4]), (11, [5, 6], [7]), (17, [8], [9])],
    "bestiaire": [(5, [1, 2], [3, 4]), (11, [5, 6], [7, 8]), (17, [9, 10], [11])],
    "marche": [(5, [1, 2, 3], [4, 5, 6]), (10, [7, 8, 9], [10, 11, 12]), (15, [13, 14, 15], [16, 17]), (20, [18, 19], [20])]}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref_livre.py"), encoding="utf-8").read())   # dessin du livre


_NOMMEES = {"black": "000000", "dark_blue": "0000AA", "dark_green": "00AA00", "dark_aqua": "00AAAA", "dark_red": "AA0000",
            "dark_purple": "AA00AA", "gold": "FFAA00", "gray": "AAAAAA", "dark_gray": "555555", "blue": "5555FF",
            "green": "55FF55", "aqua": "55FFFF", "red": "FF5555", "light_purple": "FF55FF", "yellow": "FFFF55", "white": "FFFFFF"}


def encre(col):
    """Couleur de texte lisible sur le parchemin : la teinte d'origine, assombrie ; blanc et gris passent en brun."""
    h = _NOMMEES.get(col, col.lstrip("#"))
    try:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    except ValueError:
        return "#3E2A1A"
    if max(r, g, b) - min(r, g, b) < 24:
        return "#3E2A1A" if max(r, g, b) > 200 else "#6B5640"
    if r > 200 and g > 200 and b < 140:   # jaune : un or sombre plutôt qu'un kaki
        return "#8C6A08"
    k = 135 / max(r, g, b)
    return "#%02X%02X%02X" % (int(r * k), int(g * k), int(b * k))


def panneau(nom, W, H, mix, cases):
    """cases : liste de dicts {x, ligne (ligne du nom sous l'icône), icone, cadre, nom, couleur, info (texte fixe ou None),
    var (True si l'info est variable : $(iK) puis $(pK)), est (largeur estimée de l'info variable)}."""
    livre = nom in LIVRE_ACTIF
    if livre:   # 26/11/2026 : page du livre, sous la bande des signets ; les icônes sont rangées par page (LIVRE_DISPO)
        W = max(W, 400)
        if nom in LIVRE_DISPO:
            cases = [dict(c) for c in cases]
            for ligne, gauche, droite in LIVRE_DISPO[nom]:
                for page, ks in ((0, gauche), (1, droite)):
                    for k, x in zip(ks, livre_colonnes(W, len(ks), page)):
                        cases[k - 1]["x"], cases[k - 1]["ligne"] = x, ligne
        cases = [dict(c, ligne=c["ligne"] + LIVRE_T // 9) for c in cases]
        H += LIVRE_T + 9   # + une ligne de marge en bas pour les ornements
        im = _fond_livre(W, H, [(c["x"], 9 * c["ligne"] - 15) for c in cases], "livre-" + nom)
    else:
        im = _fond_mixte(mix, W, H, "panneau-" + nom)   # blocs mêlés + cadre de pierre noire (ref_arbre.py)
    cf, af = fond_glyphes(f"pan_{nom}", im)
    noeuds = []
    for k, c in enumerate(cases, 1):
        ic = _tex(c["icone"]).resize((16, 16), _Img.NEAREST)
        cy = 9 * c["ligne"] - 15
        et = {e: _glyphe(f"pan_{nom}_{k}_{e}", _noeud_img(ic, c.get("cadre", "task"), e), cy - 13) for e in PAN_ETATS}
        noeuds.append({"x": c["x"] - 13, "etats": {e: v[0] for e, v in et.items()}, "adv": et["on"][1]})
    if livre:
        # marque-pages : 3 sur chaque page, alignés sur les colonnes de la page
        xs = livre_colonnes(W, 3, 0) + livre_colonnes(W, 3, 1)
        for i, (ic, nm, cmd, col) in enumerate(LIVRE_ONGLETS_PAR.get(nom, LIVRE_ONGLETS)):
            img = _signet(_tex(ic).resize((16, 16), _Img.NEAREST), col, LIVRE_ACTIF[nom] == i)
            car, adv = _glyphe(f"pan_{nom}_onglet{i}", img, 0)
            noeuds.append({"x": xs[i] - SIG_W // 2, "etats": {e: car for e in PAN_ETATS}, "adv": adv, "fixe": "on",
                           "clic": cmd, "survol": [{"text": nm, "color": "#%02X%02X%02X" % col, "bold": True}]})
    PANNEAUX[nom] = {"W": W, "H": H, "fond": cf, "adv": af, "cases": cases, "noeuds": noeuds, "livre": livre}


def pad(n):
    """Caractère(s) d'espace de la police de l'arbre pour n pixels (n peut être négatif)."""
    return _esp(n)


def panneau_contenu(nom, clics, survols, etats=None):
    """Liste de composants (dicts) du plain_message. clics[k] : commande ; survols[k] : composant d'infobulle ;
    etats[k] : nom d'état fixe ou None pour « $(aK) » (rempli par le pack avec PANNEAUX_JSON[nom].etats)."""
    P = PANNEAUX[nom]
    W = P["W"]
    comps = [dict(text=P["fond"] + _esp(-P["adv"]), **_FA)]
    for k, n in enumerate(P["noeuds"], 1):
        e = n.get("fixe") or (etats or {}).get(k)
        car = n["etats"][e] if e else f"$(a{k})"
        c = dict(text=_esp(n["x"]) + car + _esp(-(n["x"] + n["adv"])), **_FA)
        if n.get("clic") or clics.get(k):
            c["click_event"] = {"action": "run_command", "command": n.get("clic") or clics[k]}
        if n.get("survol") or survols.get(k):
            c["hover_event"] = {"action": "show_text", "value": n.get("survol") or survols[k]}
        comps.append(c)
    ink = (lambda col: encre(col)) if P.get("livre") else (lambda col: col)
    txt = (lambda t_, col: {"text": t_, "color": ink(col), "font": "minecraft:default", "shadow_color": 0}) if P.get("livre") else \
        (lambda t_, col: {"text": t_, "color": col, "font": "minecraft:default"})
    comps.append(dict(text=_esp(W), **_FA))
    # libellés, ligne par ligne
    nl = max(c["ligne"] + (1 if c.get("info") is not None or c.get("var") else 0) for c in P["cases"]) + 1
    nl = max(nl, (P["H"] + 8) // 9 + 1)   # assez de lignes pour toute la hauteur du dessin (sinon le bas est coupé)
    lignes = {i: [] for i in range(1, nl)}
    for k, c in enumerate(P["cases"], 1):
        if c.get("nomvar"):   # nom caché tant que pas découvert : $(nK) puis rattrapage $(qK)
            lignes[c["ligne"]].append((c["x"], [(f"$(n{k})", c.get("couleur", "white"), larg_txt(c["nom"]))], ("q", "s", k)))
        else:
            lignes[c["ligne"]].append((c["x"], [(c["nom"], c.get("couleur", "white"), larg_txt(c["nom"]))], None))
        if c.get("var"):
            lignes[c["ligne"] + 1].append((c["x"], [(f"$(i{k})", "gray", c.get("est", 30))], ("p", "r", k)))
        elif c.get("info") is not None:
            lignes[c["ligne"] + 1].append((c["x"], [(c["info"], "gray", larg_txt(c["info"]))], None))
    for i in range(1, nl):
        comps.append({"text": "\n", "font": "minecraft:default"})
        cur = 0
        for x, parts, kvar in sorted(lignes[i]):
            w_ = sum(p[2] for p in parts)
            x0 = x - w_ // 2
            comps.append(dict(text=_esp(x0 - cur), **_FA))
            if kvar:   # texte variable : rattrapage avant et après, choisis par le pack dans « pads » selon sa largeur réelle
                comps.append(dict(text=f"$({kvar[0]}{kvar[2]})", **_FA))
            for t_, col, _w in parts:
                comps.append(txt(t_, col))
            if kvar:
                comps.append(dict(text=f"$({kvar[1]}{kvar[2]})", **_FA))
            cur = x0 + w_
        comps.append(dict(text=_esp(W - cur), **_FA))
    return comps


def panneau_corps(nom, clics, survols, etats=None, largeur=None):
    """Élément de corps de dialogue en SNBT (pour les fonctions de Métiers)."""
    return snbt({"type": "minecraft:plain_message", "width": largeur or PANNEAUX[nom]["W"] + 10,
                 "contents": panneau_contenu(nom, clics, survols, etats)})


def pad_var(nom, k, texte_len_px):
    """Caractère de rattrapage pour une info variable de largeur réelle texte_len_px (estimée à c['est'])."""
    c = PANNEAUX[nom]["cases"][k - 1]
    return _esp(c.get("est", 30) - texte_len_px) if c.get("est", 30) != texte_len_px else ""


# ---------------------------------------------------------------- les panneaux
_MIXM = ("oak_log", [("oak_planks", 4), ("spruce_planks", 2), ("birch_planks", 1), ("bookshelf", 1)])
_JOBS_ORDRE = list(jobs)
_IC_J = {"b": "item/iron_axe", "f": "item/iron_hoe", "m": "item/iron_pickaxe", "c": "item/iron_sword", "p": "item/fishing_rod",
         "e": "item/lead", "n": "item/enchanted_book", "x": "item/chainmail_boots", "t": "item/emerald", "k": "item/brick"}
_cases = []
for i, j in enumerate(_JOBS_ORDRE):
    _cases.append({"x": 47 + (i % 5) * 70, "ligne": 5 if i < 5 else 11, "icone": _IC_J[j], "nom": jobs[j]["name"],
                   "couleur": jobs[j]["color"], "var": True, "est": larg_txt("niv 55")})
for i, (ic, nm) in enumerate((("item/netherite_upgrade_smithing_template", "Forge"), ("item/clock_00", "Défis"), ("item/writable_book", "Quêtes"),
                              ("item/golden_chestplate", "Armure"), ("item/spyglass", "Sommaire"), ("item/compass_00", "Plus"))):
    _cases.append({"x": 42 + i * 58, "ligne": 17, "icone": ic, "nom": nm, "couleur": "gold", "cadre": "goal"})
panneau("metiers", 374, 186, _MIXM, _cases)

_MIXC = ("terracotta", [("cut_sandstone", 3), ("chiseled_sandstone", 1), ("emerald_block", 1), ("gold_block", 1)])
_CC = [("item/emerald", "Marché", "430 objets"), ("item/gold_ingot", "Banque", "virements, épargne"), ("item/name_tag", "Hôtel des ventes", "entre joueurs"),
       ("item/clock_00", "Bourse", "cours du jour"), ("item/blaze_powder", "Spawners", "à poser chez toi"), ("item/compass_00", "Plus", "classements, aide")]
panneau("commerce", 400, 136, _MIXC, [{"x": 80 + (i % 3) * 120, "ligne": 5 if i < 3 else 11, "icone": ic, "nom": nm, "info": inf,
                                        "couleur": "green", "cadre": "goal" if i == 0 else "task"} for i, (ic, nm, inf) in enumerate(_CC)])

# 26/11/2026 : page Marché du Commerce (les 17 catégories dans l'ordre de commerce/sources/catalogue.py, puis Index,
# Bourse et « Tout vendre »). Noms courts : le nom complet et la description sont dans l'infobulle, posée par Commerce.
MARCHE_CASES = [("block/stone_bricks", "Pierres", "gray"), ("block/grass_block_side", "Terre, glace", "green"),
                ("block/poppy", "Plantes", "red"), ("block/oak_log", "Bûches", "gold"), ("block/oak_planks", "Planches", "gold"),
                ("block/red_wool", "Laines", "red"), ("block/cyan_concrete", "Béton", "aqua"),
                ("block/light_blue_stained_glass", "Verre", "aqua"), ("item/iron_ingot", "Minerais", "gray"),
                ("block/quartz_block_side", "Nether, End", "dark_red"), ("item/wheat", "Agriculture", "green"),
                ("item/leather", "Élevage", "light_purple"), ("item/salmon", "Pêche", "aqua"), ("item/bread", "Cuisine", "gold"),
                ("item/lantern", "Utilitaires", "gold"), ("item/diamond", "Trésors", "light_purple"), ("item/nether_star", "Boss", "gold"),
                ("item/spyglass", "Index A à Z", "gold"), ("item/clock_00", "Bourse", "green"), ("item/bundle", "Tout vendre", "dark_red")]
panneau("marche", 440, 203, None, [{"x": 0, "ligne": 5, "icone": ic, "nom": nm, "couleur": col,
                                    "cadre": "challenge" if i == 19 else ("goal" if i >= 17 else "task")}
                                   for i, (ic, nm, col) in enumerate(MARCHE_CASES)])

_MIXS = ("dark_oak_planks", [("oak_planks", 3), ("stone_bricks", 2), ("mossy_stone_bricks", 1), ("bookshelf", 1)])
_SC = [("item/iron_pickaxe", "Métiers", "gold", "niveaux, arbres"), ("item/emerald", "Commerce", "green", "marché, banque"),
       ("item/lead", "Compagnons", "#C878FF", "ils te suivent"), ("item/bone", "Bestiaire", "#D03030", "monstres, primes"),
       ("item/name_tag", "Mon profil", "yellow", "ton parcours"), ("item/book", "Guide", "white", "bien démarrer"),
       ("block/furnace_front_on", "Atelier", "#F7C843", "des objets utiles"),
       ("block/grass_block_side", "Parcelles", "#3FA34D", "ton terrain"),
       ("item/gold_nugget", "Casino", "#B040D0", "faites vos jeux")]   # 11/12/2026 : Casino seul en bas de la page droite   # 11/12/2026 : Parcelles à côté de l'Atelier   # 06/12/2026 : Atelier à la place d'Industrie
panneau("serveur", 400, 190, _MIXS, [{"x": 80 + (i % 3) * 120, "ligne": 5 if i < 3 else 11, "icone": ic, "nom": nm, "couleur": col,
                                       "info": inf, "cadre": "challenge" if i == 8 else ("goal" if i < 4 else "task")} for i, (ic, nm, col, inf) in enumerate(_SC)])

_MIXK = ("oak_log", [("moss_block", 3), ("podzol_top", 1), ("rooted_dirt", 1), ("mossy_cobblestone", 1)])
_KC = [("item/bone", "Loup"), ("item/cod", "Chat"), ("item/feather", "Perroquet"), ("item/snowball", "Bonhomme de neige"),
       ("item/amethyst_shard", "Allay"), ("item/iron_ingot", "Golem"), ("item/ghast_tear", "Ghast joyeux"), ("item/dragon_breath", "Dragon"),
       ("item/nether_star", "Wither")]
panneau("compagnons", 400, 190, _MIXK, [{"x": 80 + (i % 3) * 120, "ligne": 5 + 6 * (i // 3), "icone": ic, "nom": nm, "couleur": "#E0A040",
                                          "var": True, "est": larg_txt("niv 15"), "cadre": "challenge" if i >= 6 else "task"}
                                         for i, (ic, nm) in enumerate(_KC)])

_MIXB = ("dark_oak_log", [("deepslate", 3), ("cobbled_deepslate", 2), ("mossy_cobblestone", 1), ("coarse_dirt", 1)])
_BC = [("item/ender_eye", "SlenderMan"), ("item/diamond_pickaxe", "Herobrine"), ("item/goat_horn", "Siren Head"), ("item/candle", "La Nonne"),
       ("item/red_dye", "Le Clown"), ("item/iron_chain", "Pinhead"), ("item/white_dye", "Dame blanche"), ("item/bone", "Loup-garou"),
       ("item/blaze_powder", "Feu follet"), ("item/lantern", "Rôdeur"), ("item/ink_sac", "Croque-mitaine")]
panneau("bestiaire", 400, 190, _MIXB, [{"x": 65 + (i % 4) * 90, "ligne": 5 + 6 * (i // 4), "icone": ic, "nom": nm, "couleur": "#D03030",
                                        "var": True, "est": larg_txt("12 victoires"), "nomvar": True, "cadre": "challenge" if i == 10 else "task"}
                                       for i, (ic, nm) in enumerate(_BC)])


# ---------------------------------------------------------------- 28/11/2026 : livre d'Industrie (pages lues par industrie/sources)
_IAC = [("block/grass_block_side", "Mon île", "#4CAF50", "aller, revenir"), ("item/compass_00", "Que faire ?", "#4CAF50", "ton objectif"),
        ("item/map", "Tableau", "#46A0D0", "graphiques"), ("block/furnace_front_on", "Machines", "#C86E32", "acheter, poser"),
        ("item/emerald", "Halle", "#40A046", "vendre, contrats"), ("item/paper", "Cadastre", "#8C6A08", "parcelles"),
        ("item/name_tag", "Bureau", "#A464D6", "ton rang"), ("item/gold_ingot", "Banque", "#8C6A08", "garder, prêter"),
        ("item/redstone", "Laboratoire", "#A464D6", "brevets"), ("item/bundle", "Parts d'île", "#A464D6", "investir"),
        ("item/elytra", "Visiter", "#6B5640", "autres îles"), ("item/book", "Guide", "#6B5640", "comment jouer")]
panneau("ind_accueil", 400, 190, None, [{"x": 0, "ligne": 5, "icone": ic, "nom": nm, "couleur": col, "info": inf,
                                          "cadre": "goal" if i < 2 else "task"} for i, (ic, nm, col, inf) in enumerate(_IAC)])
_IT = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "industrie_fin", "sources", "tables_industrie.py"), encoding="utf-8").read(), _IT)
_IND_IC = {"carriere": "block/cobblestone", "serre": "item/sugar", "cultures": "item/wheat", "fourneau": "block/furnace_front_on",
           "chaudiere": "item/charcoal", "puits_or": "item/gold_ingot", "fonderie": "item/iron_ingot", "distill": "item/experience_bottle",
           "spawner": "item/bone", "lave": "item/lava_bucket", "puits_dia": "item/diamond", "puits_eme": "item/emerald",
           "atelier": "item/clock_00", "puits_net": "item/netherite_upgrade_smithing_template", "joaillerie": "item/amethyst_shard",
           "coeur": "item/nether_star", "forge": "item/totem_of_undying"}
_IND_NOM = {"carriere": "Carrière", "serre": "Serre hydro", "cultures": "Cultures", "fourneau": "Fourneau", "chaudiere": "Chaudière",
            "puits_or": "Puits d'or", "fonderie": "Fonderie", "distill": "Distillerie", "spawner": "Spawner", "lave": "Lave",
            "puits_dia": "Diamant", "puits_eme": "Émeraude", "atelier": "Atelier", "puits_net": "Netherite", "joaillerie": "Joaillerie",
            "coeur": "Cœur", "forge": "Forge"}


def _prix_court(n):
    if n >= 1_000_000:
        return (f"{n / 1e6:.1f}".rstrip("0").rstrip(".").replace(".", ",")) + " M"
    return f"{n // 1000} k"


panneau("ind_machines", 440, 158, None,
        [{"x": 0, "ligne": 5, "icone": _IND_IC[m], "nom": _IND_NOM[m], "couleur": _IT["FAMILLES"][_IT["FAM"][m]][1],
          "info": _prix_court(_IT["MACH"][m]["prix"]), "cadre": "task"} for m in _IT["MACH"]])

# ---------------------------------------------------------------- export pour les autres packs (Commerce, Compagnons, Bestiaire)
# contenu : composants JSON avec « §CK » (commande du clic) et « §HK » (infobulle, remplacée par un composant) ;
# etats : caractère de chaque état par case ; pads : pour une largeur réelle w (px), le caractère qui rattrape l'estimation.
PAN_EXPORT = {}
for _n, _P in PANNEAUX.items():
    _k = range(1, len(_P["cases"]) + 1)
    _pads = {}
    for _i, _c in enumerate(_P["cases"], 1):
        for (av, ap, est) in ((("p", "r", _c.get("est", 30)),) if _c.get("var") else ()) + ((("q", "s", larg_txt(_c["nom"])),) if _c.get("nomvar") else ()):
            _pads[f"{av}{_i}"] = {str(w_): [_esp((est - w_) // 2), _esp(est - w_ - (est - w_) // 2)] for w_ in range(0, 141)}
    PAN_EXPORT[_n] = {"contenu": panneau_contenu(_n, {k: f"§C{k}" for k in _k}, {k: f"§H{k}" for k in _k}),
                      "etats": {str(i): n_["etats"] for i, n_ in enumerate(_P["noeuds"], 1)}, "pads": _pads, "largeur": _P["W"] + 10}
_json.dump(PAN_EXPORT, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "panneaux.json"), "w", encoding="utf-8"), ensure_ascii=False)
