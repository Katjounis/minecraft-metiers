# -*- coding: utf-8 -*-
"""Évaluateur de mains de poker en mcfunction (Texas Hold'em 7 cartes ou vidéo poker 5 cartes).

Entrée : #x1..#x7 ca.t (cartes 0..51, -1 = absente). Carte c : rang c % 13 (0 = 2 ... 12 = As), couleur c / 13.
Sortie : #e_cat ca.t (0 carte haute, 1 paire, 2 deux paires, 3 brelan, 4 quinte, 5 couleur, 6 full, 7 carré,
8 quinte flush), #e_k1..#e_k5 (départages) et #e_sc (score comparable : plus grand = meilleure main).
Seulement des joueurs fictifs : le même code tourne dans l'interpréteur de test (tests_poker.py).
"""
S = "scoreboard players"
O = "ca.t"
R13 = range(13)


def fonctions(ns):
    F = {}
    E = f"{ns}:pk/ev"
    I = [f"{S} set #e_{v} {O} 0" for v in ("cat", "k1", "k2", "k3", "k4", "k5", "sc", "ok", "st", "sf")]
    I += [f"{S} set #e_c{r} {O} 0" for r in R13] + [f"{S} set #e_f{r} {O} 0" for r in R13]
    I += [f"{S} set #e_s{s} {O} 0" for s in range(4)]
    I += [f"{S} set #e_{v} {O} -1" for v in ("fl", "q", "t1", "t2", "p1", "p2", "p3")]
    for i in range(1, 8):
        I.append(f"execute if score #x{i} {O} matches 0..51 run {S} operation #e_x {O} = #x{i} {O}")
        I.append(f"execute if score #x{i} {O} matches 0..51 run function {E}/ajout")
    I += [f"execute if score #e_s{s} {O} matches 5.. run {S} set #e_fl {O} {s}" for s in range(4)]
    for i in range(1, 8):
        I.append(f"execute if score #e_fl {O} matches 0.. if score #x{i} {O} matches 0..51 run {S} operation #e_x {O} = #x{i} {O}")
        I.append(f"execute if score #e_fl {O} matches 0.. if score #x{i} {O} matches 0..51 run function {E}/ajout_f")
    # quintes (sur les rangs présents, puis sur les rangs de la couleur)
    for nom, pre in (("st", "c"), ("sf", "f")):
        for hgh in range(12, 3, -1):
            cond = " ".join(f"if score #e_{pre}{hgh - d} {O} matches 1.." for d in range(5))
            I.append(f"execute if score #e_{nom} {O} matches 0 {cond} run {S} set #e_{nom} {O} {hgh + 1}")
        cond = " ".join(f"if score #e_{pre}{r} {O} matches 1.." for r in (12, 0, 1, 2, 3))
        I.append(f"execute if score #e_{nom} {O} matches 0 {cond} run {S} set #e_{nom} {O} 4")
    # carrés, brelans, paires (du plus haut au plus bas)
    for r in range(12, -1, -1):
        I.append(f"execute if score #e_c{r} {O} matches 4 if score #e_q {O} matches -1 run {S} set #e_q {O} {r}")
        I.append(f"execute if score #e_c{r} {O} matches 3 if score #e_t1 {O} matches 0.. if score #e_t2 {O} matches -1 run {S} set #e_t2 {O} {r}")
        I.append(f"execute if score #e_c{r} {O} matches 3 if score #e_t1 {O} matches -1 run {S} set #e_t1 {O} {r}")
        I.append(f"execute if score #e_c{r} {O} matches 2 if score #e_p2 {O} matches 0.. if score #e_p3 {O} matches -1 run {S} set #e_p3 {O} {r}")
        I.append(f"execute if score #e_c{r} {O} matches 2 if score #e_p1 {O} matches 0.. if score #e_p2 {O} matches -1 run {S} set #e_p2 {O} {r}")
        I.append(f"execute if score #e_c{r} {O} matches 2 if score #e_p1 {O} matches -1 run {S} set #e_p1 {O} {r}")
    # catégories, de la meilleure à la moins bonne (#e_ok = déjà trouvée)
    I += [f"execute if score #e_sf {O} matches 1.. run function {E}/c8",
          f"execute if score #e_ok {O} matches 0 if score #e_q {O} matches 0.. run function {E}/c7",
          f"execute if score #e_ok {O} matches 0 if score #e_t1 {O} matches 0.. if score #e_t2 {O} matches 0.. run function {E}/c6",
          f"execute if score #e_ok {O} matches 0 if score #e_t1 {O} matches 0.. if score #e_p1 {O} matches 0.. run function {E}/c6",
          f"execute if score #e_ok {O} matches 0 if score #e_fl {O} matches 0.. run function {E}/c5",
          f"execute if score #e_ok {O} matches 0 if score #e_st {O} matches 1.. run function {E}/c4",
          f"execute if score #e_ok {O} matches 0 if score #e_t1 {O} matches 0.. run function {E}/c3",
          f"execute if score #e_ok {O} matches 0 if score #e_p2 {O} matches 0.. run function {E}/c2",
          f"execute if score #e_ok {O} matches 0 if score #e_p1 {O} matches 0.. run function {E}/c1",
          f"execute if score #e_ok {O} matches 0 run function {E}/c0"]
    # score = cat * 13^5 + k1 * 13^4 + ... + k5
    I += [f"{S} operation #e_sc {O} = #e_cat {O}"]
    for k in range(1, 6):
        I += [f"{S} operation #e_sc {O} *= #13 {O}", f"{S} operation #e_sc {O} += #e_k{k} {O}"]
    F["pk/ev/main"] = [f"{S} set #13 {O} 13"] + I
    F["pk/ev/ajout"] = [f"{S} operation #e_r {O} = #e_x {O}", f"{S} operation #e_r {O} %= #13 {O}",
                        f"{S} operation #e_u {O} = #e_x {O}", f"{S} operation #e_u {O} /= #13 {O}"] + \
        [f"execute if score #e_r {O} matches {r} run {S} add #e_c{r} {O} 1" for r in R13] + \
        [f"execute if score #e_u {O} matches {s} run {S} add #e_s{s} {O} 1" for s in range(4)]
    F["pk/ev/ajout_f"] = [f"{S} operation #e_r {O} = #e_x {O}", f"{S} operation #e_r {O} %= #13 {O}",
                          f"{S} operation #e_u {O} = #e_x {O}", f"{S} operation #e_u {O} /= #13 {O}",
                          f"execute unless score #e_u {O} = #e_fl {O} run return 0"] + \
        [f"execute if score #e_r {O} matches {r} run {S} set #e_f{r} {O} 1" for r in R13]

    # choix des départages : #e_a<r> = rangs disponibles, remplis à partir de la case #e_n jusqu'à #e_lim
    def dispo(source, exclure):
        L_ = [f"{S} set #e_a{r} {O} 0" for r in R13]
        L_ += [f"execute if score #e_{source}{r} {O} matches 1.. run {S} set #e_a{r} {O} 1" for r in R13]
        for v in exclure:
            L_ += [f"execute if score #e_{v} {O} matches {r} run {S} set #e_a{r} {O} 0" for r in R13]
        return L_

    def choisir(n, lim):
        return [f"{S} set #e_n {O} {n}", f"{S} set #e_lim {O} {lim}", f"function {E}/choisir"]

    F["pk/ev/choisir"] = [f"execute if score #e_a{r} {O} matches 1 if score #e_n {O} <= #e_lim {O} run function {E}/mettre_{r}" for r in range(12, -1, -1)]
    for r in R13:
        F[f"pk/ev/mettre_{r}"] = [f"execute if score #e_n {O} matches {k} run {S} set #e_k{k} {O} {r}" for k in range(1, 6)] + [f"{S} add #e_n {O} 1"]
    fin = [f"{S} set #e_ok {O} 1"]
    F["pk/ev/c8"] = [f"{S} set #e_cat {O} 8", f"{S} operation #e_k1 {O} = #e_sf {O}", f"{S} remove #e_k1 {O} 1"] + fin
    F["pk/ev/c7"] = [f"{S} set #e_cat {O} 7", f"{S} operation #e_k1 {O} = #e_q {O}"] + dispo("c", ["q"]) + choisir(2, 2) + fin
    F["pk/ev/c6"] = [f"{S} set #e_cat {O} 6", f"{S} operation #e_k1 {O} = #e_t1 {O}", f"{S} operation #e_k2 {O} = #e_p1 {O}",
                     f"execute if score #e_t2 {O} > #e_k2 {O} run {S} operation #e_k2 {O} = #e_t2 {O}"] + fin
    F["pk/ev/c5"] = [f"{S} set #e_cat {O} 5"] + dispo("f", []) + choisir(1, 5) + fin
    F["pk/ev/c4"] = [f"{S} set #e_cat {O} 4", f"{S} operation #e_k1 {O} = #e_st {O}", f"{S} remove #e_k1 {O} 1"] + fin
    F["pk/ev/c3"] = [f"{S} set #e_cat {O} 3", f"{S} operation #e_k1 {O} = #e_t1 {O}"] + dispo("c", ["t1"]) + choisir(2, 3) + fin
    F["pk/ev/c2"] = [f"{S} set #e_cat {O} 2", f"{S} operation #e_k1 {O} = #e_p1 {O}", f"{S} operation #e_k2 {O} = #e_p2 {O}"] + \
        dispo("c", ["p1", "p2"]) + choisir(3, 3) + fin
    F["pk/ev/c1"] = [f"{S} set #e_cat {O} 1", f"{S} operation #e_k1 {O} = #e_p1 {O}"] + dispo("c", ["p1"]) + choisir(2, 4) + fin
    F["pk/ev/c0"] = [f"{S} set #e_cat {O} 0"] + dispo("c", []) + choisir(1, 5) + fin
    return F


NOMS_MAINS = ["Carte haute", "Paire", "Deux paires", "Brelan", "Quinte", "Couleur", "Full", "Carré", "Quinte flush"]
