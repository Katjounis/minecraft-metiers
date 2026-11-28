# -*- coding: utf-8 -*-
# 28/11/2026 : Industrie dans un livre à onglets, comme les autres menus du serveur (pages dessinées par Métiers :
# metiers/sources/ref_panneaux.py, ind_accueil et ind_machines). Ouvert par le Nexus et par G, Industrie.
exec(open(os.path.join(ICI, "..", "..", "metiers", "sources", "panneaux_lib.py"), encoding="utf-8").read())

# ---------------------------------------------------------------- page d'accueil
_ACC = [(21, "Aller sur ton île, ou revenir au monde normal."), (18, "Ton objectif du moment et ce que débloque le rang suivant."),
        (22, "Graphiques : recettes, production, énergie."), (4, "Acheter une machine (clique d'abord une dalle libre sur ton île)."),
        (7, "Vendre ton stock, contrats du jour, agrandir la Halle."), (5, "Acheter des parcelles."),
        (9, "Passer de rang, Grands Œuvres."), (6, "Garder ou vendre produit par produit, prêts (rang Manufacture)."),
        (8, "Brevets : bonus permanents (rang Manufacture)."), (11, "Vendre et acheter des parts d'île (rang Consortium)."),
        (10, "Visiter l'île d'un autre joueur."), (12, "Comment jouer, en pages courtes.")]
_BLOQ = {8: 2, 9: 2, 10: 4}          # case : rang qui la débloque
_corps_acc = pan_snbt(pan_corps("ind_accueil", {k: f"trigger industrie set {v}" for k, (v, _t) in enumerate(_ACC, 1)},
                                {k: {"text": t} for k, (_v, t) in enumerate(_ACC, 1)},
                                {k: "on" for k in range(1, 13) if k not in _BLOQ}))
LA = [f"execute unless score @s i.ile matches 0.. run return run function {NS}:menu/bienvenue", f"function {NS}:tuto/objectif", val("jn", "i.jn")]
for k, r in _BLOQ.items():
    LA += [f'data modify storage {M_} a{k} set value "{pan_etat("ind_accueil", k, "off")}"',
           f'execute if score @s i.rang matches {r}.. run data modify storage {M_} a{k} set value "{pan_etat("ind_accueil", k, "on")}"']
LA += [f'data modify storage {M_} rang set value "{RANGS[1][0]}"'] + [
    f'execute if score @s i.rang matches {r} run data modify storage {M_} rang set value "{RANGS[r][0]}"' for r in range(2, 6)]
LA += [f"function {NS}:menu/livre_d with storage {M_}"]
fn("menu/livre", LA)
fn("menu/livre_d", "$dialog show @s {type:\"minecraft:multi_action\",title:" + L(T("INDUSTRIE", OR, True), T("  ·  $(rang)", "white"))
   + ",can_close_with_escape:true,pause:false,body:[" + _corps_acc + ","
   + msg(L(T("À faire : ", "green", True), T("$(obj)", "white"), T("   ·   aujourd'hui : $(jn) Écus", "gray")), 400)
   + "],actions:[{label:\"Fermer\",width:200}],columns:1}")

# ---------------------------------------------------------------- page des machines : couleur de l'icône = assez d'Écus ou non
_MCL, _MSV = {}, {}
for k, m in enumerate(ML):
    d = MACH[m]
    _MCL[k + 1] = f"trigger industrie set {700 + k}"
    _MSV[k + 1] = [{"text": d["nom"] + "\n", "color": FAMILLES[FAM[m]][1], "bold": True},
                   {"text": f"{FAMILLES[FAM[m]][0]} · rang {RANGS[d['rang']][0]}\n", "color": "gray"},
                   {"text": prod_txt(m, 1) + "\n", "color": "white"},
                   {"text": f"{mille(d['prix'])} Écus" + (f" + {d['ecl']} éclats" if d["ecl"] else ""), "color": "#F7C843"}]
_corps_mac = pan_snbt(pan_corps("ind_machines", _MCL, _MSV))
LM = []
for k, m in enumerate(ML):
    d = MACH[m]
    on, off = pan_etat("ind_machines", k + 1, "on"), pan_etat("ind_machines", k + 1, "off")
    LM += [f'data modify storage {M_} a{k + 1} set value "{off}"',
           f"execute if score @s i.rang matches {d['rang']}.. if score @s c.ecus matches {d['prix']}.. run data modify storage {M_} a{k + 1} set value \"{on}\""]
LM += [f"function {NS}:menu/machines_d with storage {M_}"]
fn("menu/comptoir", LM)
fn("menu/machines_d", "$dialog show @s {type:\"minecraft:multi_action\",title:" + T("MACHINES", OR, True)
   + ",can_close_with_escape:true,pause:false,body:[" + _corps_mac + ","
   + msg(L(T("En couleur : tu peux l'acheter. Grisée : pas assez d'Écus ou rang trop bas. Clique une dalle libre de ton île, puis la machine.", "gray")), 400)
   + "],actions:[{label:\"Fermer\",width:200}],columns:1}")

# fiche d'achat : on confirme avant de payer
for k, m in enumerate(ML):
    d = MACH[m]
    col = FAMILLES[FAM[m]][1]
    etat = [f'data modify storage {M_} ok set value "Tu peux l\'acheter."', f'data modify storage {M_} kc set value "green"']
    etat += [f"execute unless score @s c.ecus matches {d['prix']}.. run data modify storage {M_} ok set value \"Pas assez d'Écus.\"",
             f"execute unless score @s c.ecus matches {d['prix']}.. run data modify storage {M_} kc set value \"red\"",
             f"execute unless score @s i.rang matches {d['rang']}.. run data modify storage {M_} ok set value \"Rang {RANGS[d['rang']][0]} demandé.\"",
             f"execute unless score @s i.rang matches {d['rang']}.. run data modify storage {M_} kc set value \"red\""]
    fn(f"machine/voir_{k}", etat + [f"function {NS}:machine/voir_{k}_d with storage {M_}"])
    fn(f"machine/voir_{k}_d", "$" + dlg(
        T(d["nom"].upper(), col, True),
        [msg(L(T(FAMILLES[FAM[m]][0], col), T(f"  ·  {abs(d['kw'])} kW {'fournis' if d['kw'] < 0 else 'consommés'}", "gray"),
               T(f"\\n{prod_txt(m, 1)}", "white"),
               T(f"\\n\\n{mille(d['prix'])} Écus" + (f" + {d['ecl']} éclats" if d["ecl"] else ""), OR, True),
               T("  ·  ", "gray"), T("$(ok)", "$(kc)")), 300)],
        [btn(T("Acheter", "green", True), 100 + k, 140), btn(T("Retour", "white"), 4, 140)], 2))
