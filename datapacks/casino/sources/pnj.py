# -*- coding: utf-8 -*-
"""PNJ du casino et de la ville : mannequins (entité minecraft:mannequin, 1.21.9+) avec des skins dessinés ici,
et bulles de dialogue (text_display) qui changent de réplique toutes les quelques secondes.

Entrée : M.PNJ = [(x, y, z, yaw, role, nom), ...] (voir SPEC_VILLE.md). y = couche où marchent les pieds.
Sortie de generer(M, rp_assets) :
  - fonctions : {"pnj/seconde": [...], "pnj/parler": [...], "pnj/dire_<role>": [...], "pnj/gros_gain": [...], ...}
  - dec : [(x, z, "summon ..."), ...] (mannequin, bulle, pointe de la bulle)
Les skins (64 x 64) sont écrits dans rp_assets/casino/textures/entity/pnj/<role>_<n>.png et appelés par
profile:{texture:"casino:entity/pnj/<role>_<n>",model:"wide"|"slim"} (texture relative à textures/, sans .png).

Bulles : un text_display au-dessus de la tête (nom du PNJ en or, puis la réplique), fond sombre, et un petit « ▼ »
juste dessous qui sert de pointe. Chaque seconde, chaque bulle près d'un joueur a une chance sur 6 de changer de
réplique (les PNJ parlent donc en décalé), et parfois elle se tait un moment.
pnj/gros_gain (lancée en tant que joueur, à sa position) : le PNJ le plus proche commente le gros gain.
"""
import os, random, zlib
from PIL import Image

NS = "casino"
RNG_SEED = 1802

# =============================================================================================== gabarit du skin
# (x, y, largeur, hauteur) de chaque face, couche de base ; la surcouche est décalée (voir OV).
def faces(part, slim=False):
    a = 3 if slim else 4
    if part == "tete":
        return {"haut": (8, 0, 8, 8), "bas": (16, 0, 8, 8), "droite": (0, 8, 8, 8), "face": (8, 8, 8, 8),
                "gauche": (16, 8, 8, 8), "dos": (24, 8, 8, 8)}
    if part == "corps":
        return {"haut": (20, 16, 8, 4), "bas": (28, 16, 8, 4), "droite": (16, 20, 4, 12), "face": (20, 20, 8, 12),
                "gauche": (28, 20, 4, 12), "dos": (32, 20, 8, 12)}
    if part == "bras_d":
        return {"haut": (44, 16, a, 4), "bas": (44 + a, 16, a, 4), "droite": (40, 20, 4, 12), "face": (44, 20, a, 12),
                "gauche": (44 + a, 20, 4, 12), "dos": (48 + a, 20, a, 12)}
    if part == "bras_g":
        return {"haut": (36, 48, a, 4), "bas": (36 + a, 48, a, 4), "droite": (32, 52, 4, 12), "face": (36, 52, a, 12),
                "gauche": (36 + a, 52, 4, 12), "dos": (40 + a, 52, a, 12)}
    if part == "jambe_d":
        return {"haut": (4, 16, 4, 4), "bas": (8, 16, 4, 4), "droite": (0, 20, 4, 12), "face": (4, 20, 4, 12),
                "gauche": (8, 20, 4, 12), "dos": (12, 20, 4, 12)}
    if part == "jambe_g":
        return {"haut": (20, 48, 4, 4), "bas": (24, 48, 4, 4), "droite": (16, 52, 4, 12), "face": (20, 52, 4, 12),
                "gauche": (24, 52, 4, 12), "dos": (28, 52, 4, 12)}


OV = {"tete": (32, 0), "corps": (0, 16), "bras_d": (0, 16), "bras_g": (16, 0), "jambe_d": (0, 16), "jambe_g": (-16, 0)}
PARTS = ["tete", "corps", "bras_d", "bras_g", "jambe_d", "jambe_g"]


def hexa(c, a=255):
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)


def nuance(c, k):
    """Assombrit (k < 1) ou éclaircit (k > 1) une couleur RGBA."""
    if k <= 1:
        return (int(c[0] * k), int(c[1] * k), int(c[2] * k), c[3])
    return (int(c[0] + (255 - c[0]) * (k - 1)), int(c[1] + (255 - c[1]) * (k - 1)), int(c[2] + (255 - c[2]) * (k - 1)), c[3])


class Skin:
    def __init__(self, slim=False, graine=0):
        self.im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        self.slim = slim
        self.r = random.Random(graine)

    def peindre(self, part, fn, sur=False):
        """fn(face, u, v, w, h) -> couleur RGBA ou None, pour chaque pixel de chaque face de la partie."""
        dx, dy = OV[part] if sur else (0, 0)
        for face, (x, y, w, h) in faces(part, self.slim).items():
            for v in range(h):
                for u in range(w):
                    c = fn(face, u, v, w, h)
                    if c is not None:
                        self.im.putpixel((x + dx + u, y + dy + v), c)


# =============================================================================================== personnage
PEAUX = ["#f2c7a5", "#e0ac83", "#c68a5e", "#9b6a43", "#6e4a2f", "#f6d5bd"]
CHEVEUX = ["#2b1d14", "#5a3a22", "#a06a35", "#d9b45a", "#1a1a1a", "#7a7a7a", "#b5482f", "#e8e0d0"]


def personnage(p, graine):
    """p : dict de réglages. Renvoie une Image 64 x 64."""
    s = Skin(p.get("slim", False), graine)
    peau = hexa(p["peau"]); ch = hexa(p["cheveux"]); yeux = hexa(p.get("yeux", "#3a5f9a"))
    chem = hexa(p.get("chemise", "#f2f2f2")); veste = hexa(p["veste"]) if p.get("veste") else None
    pant = hexa(p.get("pantalon", "#1c1c22")); chaus = hexa(p.get("chaussures", "#111111"))
    style = p.get("coiffure", "court"); r = s.r
    paillettes = hexa(p["paillettes"]) if p.get("paillettes") else None
    motif = p.get("motif")

    # ---------------------------------------------------------------- tête
    def tete(face, u, v, w, h):
        c = peau
        if face == "haut":
            return ch if style != "chauve" else nuance(peau, 0.92)
        if face == "bas":
            return nuance(peau, 0.85)
        if face == "face":
            if style in ("court", "banane", "chignon", "raie") and v <= 1:
                c = ch
            if style == "long" and (v <= 1 or u in (0, 7)):
                c = ch
            if style == "banane" and (u in (0, 7) and v <= 5):
                c = ch
            if style == "raie" and v == 2 and u in (0, 1, 6, 7):
                c = ch
            if style == "chauve" and v == 0:
                c = nuance(peau, 0.9)
            if v == 3 and u in (1, 2, 5, 6) and style != "chauve":
                c = nuance(ch, 0.85)                       # sourcils
            if v == 4:
                if u in (1, 6):
                    c = (245, 245, 245, 255)
                if u in (2, 5):
                    c = yeux
            if v == 5 and u in (3, 4):
                c = nuance(peau, 0.88)                     # nez
            if v == 6:
                if p.get("moustache") and u in (2, 3, 4, 5):
                    c = ch
                elif u in (3, 4):
                    c = hexa(p.get("levres", "#9a4a3f"))
                elif u in (2, 5) and p.get("sourire", True):
                    c = nuance(peau, 0.75)
            if p.get("barbe") and v >= 6 and u not in (3, 4):
                c = ch
            if p.get("barbe") and v == 7:
                c = ch
            if v == 7 and not p.get("barbe"):
                c = nuance(peau, 0.93)
            if p.get("lunettes"):
                lu = hexa(p["lunettes"])
                if v == 4 and u in (1, 2, 5, 6):
                    c = lu
                if v == 4 and u in (3, 4):
                    c = nuance(lu, 1.3)
            return c
        if face in ("droite", "gauche"):
            if style == "chauve":
                return nuance(peau, 0.9) if v <= 1 and u >= 4 else peau
            if style == "long":
                return ch if (v <= 7) and not (u >= 6 and 3 <= v <= 5 and face == "droite") and not (u <= 1 and 3 <= v <= 5 and face == "gauche") else peau
            lim = 5 if style == "banane" else 2
            if v <= 1 or (face == "droite" and u <= 3 and v <= lim) or (face == "gauche" and u >= 4 and v <= lim):
                return ch
            if p.get("oreillette") and face == "droite" and v == 4 and u == 4:
                return (30, 30, 30, 255)
            if p.get("oreillette") and face == "droite" and v in (5, 6) and u == 4:
                return (200, 200, 200, 255)
            return nuance(peau, 0.95)
        if face == "dos":
            if style == "chauve":
                return nuance(peau, 0.92)
            if style == "long":
                return ch
            return ch if v <= 5 else nuance(peau, 0.93)
        return c
    s.peindre("tete", tete)

    # surcouche de tête : chapeaux, coiffures volumineuses
    chap = p.get("chapeau")

    def tete_sur(face, u, v, w, h):
        if chap == "haut_forme":
            noir = hexa(p.get("chapeau_c", "#151515"))
            if face == "haut":
                return noir
            if face in ("face", "droite", "gauche", "dos") and v <= 2:
                return hexa(p.get("ruban", "#8a1020")) if v == 2 else noir
            return None
        if chap == "casquette":
            col = hexa(p.get("chapeau_c", "#d13b3b"))
            if face == "haut":
                return col
            if face in ("droite", "gauche", "dos") and v <= 1:
                return col
            if face == "face" and v <= 1:
                return nuance(col, 0.8) if v == 1 else col
            return None
        if chap == "plumes":
            cols = [hexa(x) for x in p.get("plumes", ["#ff4fa3", "#ffd23f", "#ffffff"])]
            if face == "haut":
                return cols[(u + v) % len(cols)] if (u + v) % 2 == 0 else None
            if face == "face" and v <= 1:
                return hexa("#ffd23f") if (u + v) % 2 else hexa("#f5f5f5")
            if face in ("face", "droite", "gauche", "dos") and v == 0:
                return cols[u % len(cols)]
            return None
        if chap == "toque_voiturier":
            col = hexa(p.get("chapeau_c", "#a8141d"))
            if face == "haut":
                return col
            if face in ("face", "droite", "gauche", "dos") and v <= 1:
                return hexa("#d4af37") if v == 1 else col
            return None
        if style == "banane" and face == "face" and v == 0:
            return ch
        if style == "banane" and face == "haut" and v >= 5:
            return ch
        if style == "chignon" and face == "dos" and 1 <= v <= 3 and 2 <= u <= 5:
            return nuance(ch, 0.9)
        if style == "long" and face == "dos" and v == 7:
            return ch
        return None
    s.peindre("tete", tete_sur, sur=True)

    # ---------------------------------------------------------------- corps
    tenue = p.get("tenue", "costume")       # costume, gilet, chemise, robe, justaucorps, hawai, polo

    def tissu(base, u, v, face):
        if motif == "hawai":
            k = (u * 7 + v * 13 + {"face": 0, "dos": 3, "droite": 5, "gauche": 9, "haut": 1, "bas": 2}[face]) % 11
            if k == 0:
                return hexa(p.get("fleur", "#ffd23f"))
            if k == 5:
                return hexa("#ff6f91")
            if k in (3, 8):
                return hexa("#2e9e5b")
            return base
        if paillettes is not None and r.random() < 0.16:
            return nuance(paillettes, 1.25 + 0.3 * r.random())
        return base

    def corps(face, u, v, w, h):
        if face == "haut":
            return veste if veste and tenue in ("costume",) else (veste if tenue == "gilet" else chem)
        if face == "bas":
            return pant
        if tenue in ("costume", "gilet"):
            ext = veste
            if face == "face":
                if v == 11:
                    return hexa("#d4af37") if u in (3, 4) else (20, 20, 20, 255)        # ceinture
                ouvert = (tenue == "gilet" and u in (3, 4) and v <= 3) or (tenue == "costume" and 3 <= u <= 4 and v <= 7) or \
                         (tenue == "costume" and u in (2, 5) and v <= 3)
                if ouvert:
                    c = chem
                    if p.get("noeud") and v == 1 and 2 <= u <= 5:
                        return hexa(p["noeud"]) if u in (2, 5) else nuance(hexa(p["noeud"]), 0.75)
                    if p.get("cravate") and u in (3, 4) and v >= 1:
                        return hexa(p["cravate"]) if v < 7 else nuance(hexa(p["cravate"]), 0.8)
                    if v == 0:
                        return nuance(chem, 0.92)
                    return c
                if tenue == "costume" and u in (2, 5) and v in (4, 5):
                    return nuance(ext, 1.25)                                             # revers
                if tenue == "gilet" and u == 4 and v in (5, 7, 9):
                    return hexa("#d4af37")                                               # boutons
                if tenue == "costume" and u == 3 and v in (8, 10):
                    return hexa("#d4af37")
                if p.get("pochette") and u == 6 and v == 3:
                    return hexa(p["pochette"])
                return tissu(ext, u, v, face)
            if face == "dos":
                return tissu(ext, u, v, face) if v < 11 else (20, 20, 20, 255)
            return tissu(ext, u, v, face) if v < 11 else (20, 20, 20, 255)
        if tenue in ("chemise", "hawai", "polo"):
            base = chem
            if face == "face" and v == 11:
                return (60, 45, 30, 255)
            if face == "face" and tenue == "polo" and u in (3, 4) and v <= 2:
                return nuance(base, 0.8)
            if face == "face" and tenue == "hawai" and u == 4 and v in (3, 6, 9):
                return hexa("#f5f5f5")
            if face == "face" and tenue == "hawai" and v == 0 and u in (3, 4):
                return peau
            return tissu(base, u, v, face) if v < 11 else (60, 45, 30, 255)
        if tenue == "robe":
            base = hexa(p.get("robe", "#1a1a1a"))
            if face == "face" and v <= 1 and 2 <= u <= 5 and p.get("decollete", True):
                return peau if v == 0 else (base if u in (2, 5) else peau)
            if face == "face" and p.get("tablier") and 6 <= v and 1 <= u <= 6:
                return hexa("#f5f5f5")
            return tissu(base, u, v, face)
        if tenue == "justaucorps":
            base = hexa(p.get("robe", "#c2185b"))
            if v <= 1 and face in ("face", "dos") and not (2 <= u <= 5):
                return peau
            return tissu(base, u, v, face)
        return chem
    s.peindre("corps", corps)

    def corps_sur(face, u, v, w, h):
        if p.get("cape") and face == "dos":
            return hexa(p["cape"]) if v < 12 else None
        if p.get("cape") and face in ("droite", "gauche") and v <= 1:
            return hexa(p.get("cape_dedans", "#8a1020"))
        if tenue == "justaucorps" and face in ("face", "dos", "droite", "gauche") and v >= 9:
            cols = [hexa(x) for x in p.get("plumes", ["#ff4fa3", "#ffd23f", "#ffffff"])]
            return cols[(u + v) % len(cols)] if (u + v) % 2 == 0 else None                 # franges
        if tenue == "costume" and p.get("col_haut") and face in ("face", "droite", "gauche", "dos") and v == 0:
            return nuance(veste, 1.2)
        if paillettes is not None and face in ("face", "dos") and r.random() < 0.10:
            return nuance(paillettes, 1.6)
        return None
    s.peindre("corps", corps_sur, sur=True)

    # ---------------------------------------------------------------- bras
    manche = p.get("manches", "longues")   # longues, courtes, nues
    manche_c = veste if (veste and tenue == "costume") else (hexa(p["robe"]) if tenue in ("robe", "justaucorps") and manche != "nues" else chem)
    gants = hexa(p["gants"]) if p.get("gants") else None

    def bras(face, u, v, w, h):
        lim = {"longues": 8, "courtes": 3, "nues": -1}[manche]
        if face == "haut":
            return manche_c if lim >= 0 else peau
        if face == "bas":
            return gants or peau
        if v <= lim:
            if v == lim and manche == "longues" and veste and tenue == "costume":
                return chem                                                              # poignet de chemise
            return tissu(manche_c, u, v, face)
        return gants if gants and v >= 9 else peau
    s.peindre("bras_d", bras); s.peindre("bras_g", bras)

    def bras_sur(face, u, v, w, h):
        if p.get("cape") and face == "dos":
            return hexa(p["cape"])
        if paillettes is not None and r.random() < 0.06 and v <= 8:
            return nuance(paillettes, 1.6)
        return None
    s.peindre("bras_d", bras_sur, sur=True); s.peindre("bras_g", bras_sur, sur=True)

    # ---------------------------------------------------------------- jambes
    jupe = p.get("jupe")
    bas_c = hexa(p.get("bas", p["peau"]))

    def jambe(face, u, v, w, h):
        if face == "bas":
            return chaus
        if face == "haut":
            return hexa(jupe) if jupe else pant
        if v >= 10:
            if p.get("talons") and face == "face" and v == 10:
                return bas_c
            return chaus
        if jupe and v <= p.get("jupe_l", 3):
            return tissu(hexa(jupe), u, v, face)
        if jupe or tenue == "justaucorps":
            if p.get("resille") and (u + v) % 2 == 0:
                return (25, 25, 25, 255)
            return bas_c
        if motif == "short" and v <= 4:
            return tissu(pant, u, v, face)
        if motif == "short":
            return peau
        if face == "face" and u in (0,) and p.get("bande"):
            return hexa(p["bande"])
        return tissu(pant, u, v, face) if paillettes is not None else pant
    s.peindre("jambe_d", jambe); s.peindre("jambe_g", jambe)

    def jambe_sur(face, u, v, w, h):
        if jupe and v <= p.get("jupe_l", 3) + 1 and face != "haut" and face != "bas":
            return nuance(hexa(jupe), 0.9) if v == p.get("jupe_l", 3) + 1 else None
        return None
    s.peindre("jambe_d", jambe_sur, sur=True); s.peindre("jambe_g", jambe_sur, sur=True)
    return s.im


# =============================================================================================== catalogue des skins
def _v(**k):
    return k


SKINS = {
    "croupier": [
        _v(peau=PEAUX[0], cheveux=CHEVEUX[0], coiffure="raie", tenue="gilet", veste="#141414", chemise="#f4f4f4", noeud="#c1121f"),
        _v(peau=PEAUX[3], cheveux=CHEVEUX[4], coiffure="court", tenue="gilet", veste="#141414", chemise="#f4f4f4", noeud="#c1121f", moustache=True),
        _v(peau=PEAUX[1], cheveux=CHEVEUX[5], coiffure="chauve", tenue="gilet", veste="#1d1630", chemise="#f4f4f4", noeud="#d4af37", barbe=True),
    ],
    "croupiere": [
        _v(slim=True, peau=PEAUX[5], cheveux=CHEVEUX[3], coiffure="chignon", tenue="gilet", veste="#141414", chemise="#f4f4f4", noeud="#c1121f", levres="#c2185b"),
        _v(slim=True, peau=PEAUX[2], cheveux=CHEVEUX[0], coiffure="long", tenue="gilet", veste="#4a0d18", chemise="#f4f4f4", noeud="#d4af37", levres="#a3123a"),
        _v(slim=True, peau=PEAUX[4], cheveux=CHEVEUX[4], coiffure="chignon", tenue="gilet", veste="#141414", chemise="#f4f4f4", noeud="#7b2cbf", levres="#8e1a4c"),
    ],
    "barman": [
        _v(peau=PEAUX[1], cheveux=CHEVEUX[1], coiffure="court", tenue="gilet", veste="#3b2416", chemise="#f4f4f4", noeud="#141414", moustache=True),
        _v(peau=PEAUX[4], cheveux=CHEVEUX[4], coiffure="chauve", tenue="gilet", veste="#141414", chemise="#a3123a", cravate="#141414", barbe=True),
    ],
    "serveuse": [
        _v(slim=True, peau=PEAUX[0], cheveux=CHEVEUX[6], coiffure="chignon", tenue="robe", robe="#141414", tablier=True, manches="courtes",
           jupe="#141414", jupe_l=2, bas="#2a2a2a", talons=True, levres="#c2185b"),
        _v(slim=True, peau=PEAUX[3], cheveux=CHEVEUX[0], coiffure="long", tenue="robe", robe="#7a0e1c", tablier=True, manches="courtes",
           jupe="#7a0e1c", jupe_l=2, bas="#2a2a2a", talons=True, levres="#a3123a"),
    ],
    "vigile": [
        _v(peau=PEAUX[2], cheveux=CHEVEUX[4], coiffure="chauve", tenue="costume", veste="#0f0f12", chemise="#f4f4f4", cravate="#0f0f12",
           lunettes="#050505", oreillette=True, barbe=False),
        _v(peau=PEAUX[0], cheveux=CHEVEUX[1], coiffure="court", tenue="costume", veste="#0f0f12", chemise="#f4f4f4", cravate="#0f0f12",
           lunettes="#050505", oreillette=True),
    ],
    "chanteur": [
        _v(peau=PEAUX[0], cheveux=CHEVEUX[4], coiffure="banane", tenue="costume", veste="#f2f2f2", chemise="#f2f2f2", pantalon="#f2f2f2",
           paillettes="#d4af37", col_haut=True, chaussures="#f2f2f2", bande="#d4af37", lunettes="#d4af37"),
        _v(peau=PEAUX[3], cheveux=CHEVEUX[4], coiffure="banane", tenue="costume", veste="#5b0a91", chemise="#141414", pantalon="#141414",
           paillettes="#c0c0ff", col_haut=True, noeud="#d4af37"),
    ],
    "showgirl": [
        _v(slim=True, peau=PEAUX[5], cheveux=CHEVEUX[3], coiffure="long", tenue="justaucorps", robe="#d81b60", paillettes="#ff80ab", manches="nues",
           chapeau="plumes", plumes=["#ff4fa3", "#ffd23f", "#ffffff"], resille=True, bas="#e0b090", chaussures="#d4af37", talons=True, levres="#c2185b"),
        _v(slim=True, peau=PEAUX[2], cheveux=CHEVEUX[0], coiffure="long", tenue="justaucorps", robe="#1565c0", paillettes="#80d8ff", manches="nues",
           chapeau="plumes", plumes=["#29b6f6", "#ffffff", "#d4af37"], resille=True, bas="#a87850", chaussures="#c0c0c0", talons=True, levres="#a3123a"),
    ],
    "magicien": [
        _v(peau=PEAUX[0], cheveux=CHEVEUX[7], coiffure="court", tenue="costume", veste="#141414", chemise="#f4f4f4", noeud="#c1121f",
           chapeau="haut_forme", ruban="#c1121f", cape="#141414", cape_dedans="#a3123a", gants="#f4f4f4", moustache=True, pochette="#c1121f"),
    ],
    "voiturier": [
        _v(peau=PEAUX[1], cheveux=CHEVEUX[0], coiffure="court", tenue="costume", veste="#a8141d", chemise="#f4f4f4", noeud="#141414",
           chapeau="toque_voiturier", gants="#f4f4f4", pantalon="#141414"),
        _v(peau=PEAUX[4], cheveux=CHEVEUX[4], coiffure="court", tenue="costume", veste="#a8141d", chemise="#f4f4f4", noeud="#141414",
           chapeau="toque_voiturier", gants="#f4f4f4", pantalon="#141414"),
    ],
    "touriste": [
        _v(peau=PEAUX[5], cheveux=CHEVEUX[3], coiffure="court", tenue="hawai", chemise="#1e88e5", fleur="#ffd23f", manches="courtes",
           chapeau="casquette", chapeau_c="#e53935", pantalon="#c8a26b", motif="hawai", chaussures="#f4f4f4", lunettes="#202020"),
        _v(peau=PEAUX[2], cheveux=CHEVEUX[1], coiffure="court", tenue="hawai", chemise="#e53935", fleur="#ffffff", manches="courtes",
           pantalon="#3d5a80", motif="hawai", chaussures="#8d6e63", barbe=True),
        _v(slim=True, peau=PEAUX[0], cheveux=CHEVEUX[6], coiffure="long", tenue="polo", chemise="#ff8fab", manches="courtes",
           chapeau="casquette", chapeau_c="#f4f4f4", pantalon="#4fc3f7", motif="short", chaussures="#f4f4f4", levres="#c2185b"),
        _v(peau=PEAUX[4], cheveux=CHEVEUX[5], coiffure="chauve", tenue="hawai", chemise="#43a047", fleur="#ff8a65", manches="courtes",
           pantalon="#f4f4f4", motif="hawai", chaussures="#5d4037", lunettes="#202020", moustache=True),
    ],
}

# objets en main (main droite) par rôle
EN_MAIN = {"croupier": "minecraft:paper", "croupiere": "minecraft:paper", "barman": "minecraft:glass_bottle",
           "serveuse": "minecraft:honey_bottle", "vigile": None, "chanteur": "minecraft:end_rod", "showgirl": "minecraft:feather",
           "magicien": "minecraft:stick", "voiturier": "minecraft:tripwire_hook", "touriste": "minecraft:map"}
EN_MAIN2 = {"magicien": "minecraft:rabbit_foot", "serveuse": "minecraft:potion"}

# =============================================================================================== répliques
REPLIQUES = {
    "croupier": ["Faites vos jeux !", "Rien ne va plus !", "Les jeux sont faits.", "Le rouge sort trois fois de suite, c’est un signe.",
                 "Ici, l’Écu ne dort jamais.", "Encore une petite main ?", "La banque vous remercie de votre générosité.",
                 "Le 17 noir, toujours le 17 noir.", "Misez, les Couillons, misez !"],
    "croupiere": ["Faites vos jeux, mes chéris !", "Rien ne va plus !", "Blackjack ? Pas pour vous, désolée.",
                  "Je distribue, vous priez.", "Une carte de plus ? Courageux.", "Le jackpot n’attend que vous.",
                  "On ne compte pas les cartes ici, hein.", "La chance sourit aux audacieux. Et à la banque."],
    "barman": ["Un cocktail, monsieur ?", "Le Couillon Spritz, spécialité maison.", "Ici on paie en Écus, pas en promesses.",
               "Vous avez une tête à avoir perdu au blackjack.", "Le jackpot ? Je l’ai vu sortir une fois, en 1987.",
               "Un verre pour oublier la roulette ?", "Sec, secoué, et jamais remboursé.", "La maison offre les glaçons."],
    "serveuse": ["Un cocktail, monsieur ?", "Champagne pour le gagnant !", "Attention, plateau qui passe !",
                 "Vous reprendrez bien un petit tapis ?", "Les machines à sous sont chaudes ce soir.",
                 "Pourboire en Écus accepté.", "Table 7, votre whisky arrive !", "Souriez, vous êtes ruiné."],
    "vigile": ["Pas de triche ici, l’ami.", "Je vous ai à l’œil.", "Gardez vos mains sur la table.", "On ne court pas dans le casino.",
               "Le dernier qui a compté les cartes dort dans la mare.", "Badge ? Non ? Alors circulez.",
               "Sécurité. Tout va bien.", "Pas de creeper dans la salle, merci."],
    "chanteur": ["Thank you, thank you very much !", "Viva Las Couillons !", "Love me tender, love me Écus...",
                 "Ce soir, je chante pour le jackpot !", "Un tonnerre d’applaudissements !", "Hound dog, hound dog...",
                 "Elvis n’a jamais quitté le casino.", "Tout le monde danse !"],
    "showgirl": ["Bienvenue au Grand Couillon !", "Le spectacle commence à minuit !", "Paillettes et Écus, ma devise.",
                 "Un selfie ? Deux Écus.", "Les plumes, c’est du vrai phénix.", "Ce soir, on illumine le Strip !",
                 "Souriez, vous êtes à Las Couillons !", "Bisous du cabaret !"],
    "magicien": ["Votre carte... est un 7 de cœur ?", "Et hop, vos Écus ont disparu !", "Rien dans les mains, rien dans les poches.",
                 "Abracadabra... jackpot ! Ah non.", "Je peux faire disparaître votre solde. Ah, c’est déjà fait.",
                 "Choisissez une carte, n’importe laquelle.", "Le lapin s’appelle Écu.", "La magie, c’est 90 % de chance."],
    "voiturier": ["Je gare votre cheval, monsieur ?", "Votre monture sera bien gardée.", "Bienvenue au Grand Couillon !",
                  "Le parking est offert, la roulette non.", "Clés du cochon, s’il vous plaît.", "Belle selle, monsieur.",
                  "Le casino est tout droit, au bout du lac.", "Bonne chance là-dedans !"],
    "touriste": ["Wow, c’est grand !", "J’ai tout misé sur le rouge... il est sorti noir.", "Quelqu’un a vu ma femme ?",
                 "Encore une partie et j’arrête. Promis.", "Le buffet est à volonté ?", "J’ai gagné 100 Écus ! J’en ai perdu 10 000.",
                 "Las Couillons, c’est mieux que Paris.", "Une photo devant la fontaine !", "Mon hôtel a 400 étages."],
}
GROS_GAIN = ["Incroyable ! Le casino va devoir vendre ses lustres !", "Félicitations ! Le patron va pleurer.",
             "Champagne pour le grand gagnant !", "Quelle chance, je n’avais jamais vu ça !", "Rejouez tout, voyons !"]


# =============================================================================================== textes SNBT
def _esc(t):
    return t.replace("\\", "\\\\").replace('"', '\\"')


def _arg(c):
    """Couleur ARGB (int signé 32 bits) pour le fond des text_display."""
    return c - (1 << 32) if c >= (1 << 31) else c


FOND = _arg(0xE61E1B24)              # fond de bulle : presque noir, presque opaque
FOND_T = "#1E1B24"                   # pointe de la bulle (même couleur)


def texte_bulle(nom, ligne):
    if nom:
        return f'[{{text:"{_esc(nom)}\\n",color:"#FFC94A",bold:true}},{{text:"{_esc(ligne)}",color:"white",bold:false}}]'
    return f'{{text:"{_esc(ligne)}",color:"white"}}'


def _role(r):
    return r if r in SKINS else "touriste"


# =============================================================================================== generer
def generer(M, rp_assets):
    """Écrit les skins, renvoie (fonctions, dec)."""
    dossier = os.path.join(rp_assets, NS, "textures", "entity", "pnj")
    os.makedirs(dossier, exist_ok=True)
    for role, variantes in SKINS.items():
        for k, p in enumerate(variantes, 1):
            personnage(p, zlib.crc32(f"{role}{k}".encode())).save(os.path.join(dossier, f"{role}_{k}.png"))

    dec = []
    for (x, y, z, yaw, role, nom) in M.PNJ:
        role = _role(role)
        fx = x + 0.5 if isinstance(x, int) else x
        fz = z + 0.5 if isinstance(z, int) else z
        fy = float(y)
        h = zlib.crc32(f"{x},{y},{z}".encode())
        k = h % len(SKINS[role]) + 1
        slim = SKINS[role][k - 1].get("slim", False)
        eq = []
        if EN_MAIN.get(role):
            eq.append(f'mainhand:{{id:"{EN_MAIN[role]}",count:1}}')
        if EN_MAIN2.get(role):
            eq.append(f'offhand:{{id:"{EN_MAIN2[role]}",count:1}}')
        eqs = f",equipment:{{{','.join(eq)}}}" if eq else ""
        tag_r = f"casino.r_{role}"
        man = (f'summon minecraft:mannequin {fx:.2f} {fy:.2f} {fz:.2f} {{Tags:["casino.e","casino.pnj","casino.man","{tag_r}"],'
               f'profile:{{texture:"{NS}:entity/pnj/{role}_{k}",model:"{"slim" if slim else "wide"}"}},'
               f'pose:"standing",main_hand:"right",immovable:1b,hide_description:1b,Invulnerable:1b,Silent:1b,NoGravity:1b,'
               f'Rotation:[{float(yaw):.1f}f,0f]{eqs}}}')
        premiere = REPLIQUES[role][h % len(REPLIQUES[role])]
        bulle = (f'summon minecraft:text_display {fx:.2f} {fy + 2.28:.2f} {fz:.2f} {{Tags:["casino.e","casino.pnj","casino.bulle","{tag_r}"],'
                 f'billboard:"center",alignment:"center",line_width:150,background:{FOND},shadow:0b,see_through:0b,view_range:0.6f,'
                 f'brightness:{{block:15,sky:15}},'
                 f'transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.55f,0.55f,0.55f]}},'
                 + (f'CustomName:"{_esc(nom)}",' if nom else "") + f'text:{texte_bulle(nom, premiere)}}}')
        queue = (f'summon minecraft:text_display {fx:.2f} {fy + 2.13:.2f} {fz:.2f} {{Tags:["casino.e","casino.pnj","casino.queue"],'
                 f'billboard:"center",background:0,shadow:0b,view_range:0.6f,brightness:{{block:15,sky:15}},'
                 f'transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.7f,0.7f,0.7f]}},'
                 f'text:{{text:"▼",color:"{FOND_T}"}}}}')
        ix, iz = int(fx // 1), int(fz // 1)
        dec += [(ix, iz, man), (ix, iz, bulle), (ix, iz, queue)]

    # ------------------------------------------------------------------ fonctions
    F = {}
    # chaque seconde : les bulles proches d'un joueur (40 blocs) ont 1 chance sur 6 de changer
    F["pnj/seconde"] = [
        "execute as @a at @s if dimension casino:casino run tag @e[type=minecraft:text_display,tag=casino.bulle,distance=..40] add casino.bproche",
        f"execute as @e[type=minecraft:text_display,tag=casino.bproche] at @s run function {NS}:pnj/tour",
        "tag @e[type=minecraft:text_display,tag=casino.bproche] remove casino.bproche"]
    F["pnj/tour"] = ["execute store result score #pr ca.t run random value 1..6",
                     f"execute if score #pr ca.t matches 1 run function {NS}:pnj/parler"]
    # parler : 1 fois sur 5 la bulle se tait, sinon nouvelle réplique du rôle (avec le nom gardé en première ligne)
    parler = ["execute store result score #pt ca.t run random value 1..5",
              f"execute if score #pt ca.t matches 1 run return run function {NS}:pnj/taire"]
    for role in REPLIQUES:
        parler.append(f"execute if entity @s[tag=casino.r_{role}] run return run function {NS}:pnj/dire_{role}")
    F["pnj/parler"] = parler
    F["pnj/taire"] = ["data merge entity @s {text:\"\",background:0}",
                      "execute positioned ~ ~-0.15 ~ run data merge entity @e[type=minecraft:text_display,tag=casino.queue,distance=..0.3,limit=1,sort=nearest] {text:\"\"}"]
    montrer = f"execute positioned ~ ~-0.15 ~ run data merge entity @e[type=minecraft:text_display,tag=casino.queue,distance=..0.3,limit=1,sort=nearest] {{text:{{text:\"▼\",color:\"{FOND_T}\"}}}}"
    for role, lignes in REPLIQUES.items():
        L = [f"execute store result score #pl ca.t run random value 1..{len(lignes)}"]
        for k, l in enumerate(lignes, 1):
            # le nom (première ligne de la bulle) est conservé : on ne remplace que la 2e partie
            L.append(f"execute if score #pl ca.t matches {k} run data modify storage {NS}:t pl set value \"{_esc(l)}\"")
        L += [f"function {NS}:pnj/ecrire", montrer]
        F[f"pnj/dire_{role}"] = L
    # écrire : réécrit toute la bulle ; le nom du PNJ est gardé dans le CustomName (texte simple) de la bulle
    F["pnj/ecrire"] = [
        "data modify entity @s background set value " + str(FOND),
        f"execute if data entity @s CustomName run data modify storage {NS}:t nm set from entity @s CustomName",
        f"execute if data entity @s CustomName run return run function {NS}:pnj/ecrire_nom with storage {NS}:t",
        f"function {NS}:pnj/ecrire_seul with storage {NS}:t"]
    F["pnj/ecrire_nom"] = ['$data merge entity @s {text:[{text:"$(nm)\\n",color:"#FFC94A",bold:true},{text:"$(pl)",color:"white",bold:false}]}']
    F["pnj/ecrire_seul"] = ['$data merge entity @s {text:{text:"$(pl)",color:"white"}}']
    # gros gain : à lancer en tant que joueur, à sa position
    gg = ["execute store result score #pl ca.t run random value 1..%d" % len(GROS_GAIN)]
    for k, l in enumerate(GROS_GAIN, 1):
        gg.append(f"execute if score #pl ca.t matches {k} run data modify storage {NS}:t pl set value \"{_esc(l)}\"")
    gg.append(f"execute as @e[type=minecraft:text_display,tag=casino.bulle,distance=..24,sort=nearest,limit=1] at @s run function {NS}:pnj/crier")
    F["pnj/gros_gain"] = gg
    F["pnj/crier"] = [f"function {NS}:pnj/ecrire", montrer,
                      "execute as @a[distance=..16] at @s run playsound minecraft:entity.villager.celebrate master @s ~ ~ ~ 0.8 1.2"]
    return F, dec


# =============================================================================================== aperçu (python3 pnj.py)
def apercu(sortie):
    """Planche : chaque skin à plat (x4) et une vue de face reconstituée (x6)."""
    import io
    rangs = [(role, k, p) for role, vs in SKINS.items() for k, p in enumerate(vs, 1)]
    cw, ch = 64 * 4 + 16 * 6 + 30, 32 * 6 + 20
    W = 4 * cw
    H = ((len(rangs) + 3) // 4) * ch
    planche = Image.new("RGBA", (W, H), (60, 60, 70, 255))
    for i, (role, k, p) in enumerate(rangs):
        im = personnage(p, zlib.crc32(f"{role}{k}".encode()))
        X, Y = (i % 4) * cw, (i // 4) * ch
        plat = Image.new("RGBA", (64, 64), (120, 120, 130, 255)); plat.alpha_composite(im)
        planche.paste(plat.resize((256, 256), Image.NEAREST).crop((0, 0, 256, 256)).resize((128, 128), Image.NEAREST), (X + 4, Y + 4))
        f = face_avant(im, p.get("slim", False))
        planche.paste(f.resize((16 * 6, 32 * 6), Image.NEAREST), (X + 140, Y + 4), f.resize((16 * 6, 32 * 6), Image.NEAREST))
    planche.save(sortie)


def face_avant(im, slim):
    """Vue de face (16 x 32) : tête, corps, bras, jambes, surcouches."""
    out = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    a = 3 if slim else 4

    def coller(part, dx, dy, sur=False):
        x, y, w, h = faces(part, slim)["face"]
        if sur:
            ox, oy = OV[part]; x += ox; y += oy
        out.alpha_composite(im.crop((x, y, x + w, y + h)), (dx, dy))
    coller("tete", 4, 0); coller("corps", 4, 8)
    coller("bras_d", 4 - a, 8); coller("bras_g", 12, 8)
    coller("jambe_d", 4, 20); coller("jambe_g", 8, 20)
    for part, dx, dy in (("tete", 4, 0), ("corps", 4, 8), ("bras_d", 4 - a, 8), ("bras_g", 12, 8), ("jambe_d", 4, 20), ("jambe_g", 8, 20)):
        coller(part, dx, dy, sur=True)
    return out


if __name__ == "__main__":
    import sys
    apercu(sys.argv[1] if len(sys.argv) > 1 else "apercu_pnj.png")
