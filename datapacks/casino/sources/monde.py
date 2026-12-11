# -*- coding: utf-8 -*-
"""Grille commune de la dimension casino:casino (ville + casino géant), remplie par ville.py et casino_bati.py.

Coordonnées absolues de la dimension. x et z de -160 à 159, y de 40 à 231.
Sol de la ville : dessus à y = 64 (on marche en y = 65).
Les blocs s'écrivent avec ou sans « minecraft: », états compris : "stone_bricks", "oak_stairs[facing=north]".
Les entités (summon...) vont dans DEC sous la forme (x, z, commande) : le moteur les lance quand leur zone est chargée.
"""
import numpy as np

X0, X1, Z0, Z1, Y0, Y1 = -160, 159, -160, 159, 40, 231


class Monde:
    def __init__(self):
        self.g = np.zeros((X1 - X0 + 1, Y1 - Y0 + 1, Z1 - Z0 + 1), dtype=np.uint16)   # 0 = rien (vide)
        self.pal = [None]
        self.idx = {}
        self.DEC = []           # (x, z, "summon ...")
        self.ANIM = []          # commandes lancées chaque seconde (in casino:casino) quand un joueur est dans la dimension
        self.PNJ = []           # (x, y, z, yaw, role, nom) : PNJ à poser (pnj.py)

    def _id(self, b):
        if b is None:
            return 0
        if ":" not in b.split("[")[0]:
            b = "minecraft:" + b
        if b not in self.idx:
            self.idx[b] = len(self.pal)
            self.pal.append(b)
        return self.idx[b]

    def dedans(self, x, y, z):
        return X0 <= x <= X1 and Y0 <= y <= Y1 and Z0 <= z <= Z1

    def P(self, x, y, z, b):
        """Pose un bloc. b = None efface (redevient vide). « air » pose de l'air explicite (creuse)."""
        if self.dedans(x, y, z):
            self.g[x - X0, y - Y0, z - Z0] = self._id(b)

    def BX(self, x1, y1, z1, x2, y2, z2, b):
        xa, xb = sorted((x1, x2)); ya, yb = sorted((y1, y2)); za, zb = sorted((z1, z2))
        xa, xb = max(xa, X0), min(xb, X1); ya, yb = max(ya, Y0), min(yb, Y1); za, zb = max(za, Z0), min(zb, Z1)
        if xa > xb or ya > yb or za > zb:
            return
        self.g[xa - X0:xb - X0 + 1, ya - Y0:yb - Y0 + 1, za - Z0:zb - Z0 + 1] = self._id(b)

    def get(self, x, y, z):
        if not self.dedans(x, y, z):
            return None
        return self.pal[self.g[x - X0, y - Y0, z - Z0]]
