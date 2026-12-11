# Spec commune : Las Vegas des Couillons (dimension casino:casino)

Grille partagée : `sources/monde.py` (classe Monde : P, BX, get, DEC, ANIM, PNJ). x, z de -160 à 159 ; y de 40 à 231.
Sol de la ville : dessus à y = 64 (on marche en y = 65), fondation pleine de y = 58 à 63 sous toute la ville (ville.py la pose).
Nuit fixe (dimension sans ciel). Tout doit être éclairé (froglights, lanternes, lampes), pas de monstres.

## Zones (propriétaire)
- Casino géant « Le Grand Couillon » : x -64..63, z -150..-52, jusqu'à y 200 → **casino_bati.py**. Façade principale au sud (z = -52), entrée centrée sur x = 0 (portes x -6..5).
- Promenade devant le casino : z -51..-47 → ville.py.
- Lac des fontaines (façon Bellagio) : x -56..55, z -46..-10 → ville.py, avec un pont-allée central x -4..3 qui le traverse jusqu'à l'entrée du casino.
- Esplanade d'arrivée : z -9..5 → ville.py. **Point d'arrivée des joueurs : (0.5, 65, -3.5) regard vers le nord (yaw 180)**, sol sûr et dégagé autour.
- Le Strip (grand boulevard est-ouest) : z 6..40 sur toute la largeur → ville.py.
- Tout le reste (côtés x < -64 et x > 63 pour z < 6, et tout z > 40) : tours, hôtels-casinos de façade, palmiers, néons → ville.py.

## Accroches de jeu (entités, à mettre dans M.DEC sous forme (x, z, "summon ..."))
Toutes les entités ont le tag "casino.e" (le moteur les tue avant de reposer le décor).
- Interaction qui ouvre un jeu : `summon minecraft:interaction X Y Z {Tags:["casino.e","casino.i","casino.gN"],width:Wf,height:Hf,response:1b}`
  N = 1 machine à sous, 2 roulette, 3 blackjack, 4 pile ou face, 5 dés du Sept, 6 tickets à gratter, 9 sortie (ramène le joueur chez lui).
- text_display tag "casino.jack" : LE grand affichage du jackpot (un seul). "casino.jack2" : affichages secondaires du jackpot (autant qu'on veut). "casino.rec" : affichage du plus gros gain (un seul).
- item_display tag "casino.roue" : roue de roulette qui tourne (le moteur réécrit sa transformation : échelle [1.7,0.12,1.7], rotation autour de y).
- Syntaxe 26.x : composants de texte en SNBT (`text:{text:"...",color:"gold"}`), pas de JSON en chaîne. Pas de bloc « chain » (renommé en 26.x) : utiliser end_rod, barreaux de fer, etc.

## PNJ (M.PNJ, posés et animés par pnj.py)
Entrée : (x, y, z, yaw, role, nom). y = couche où marchent ses pieds. yaw : 0 = regarde le sud, 90 = ouest, 180 = nord, -90 = est.
Rôles : "croupier", "croupiere", "barman", "serveuse", "vigile", "chanteur", "touriste", "voiturier", "magicien", "showgirl".

## Fonctions attendues
- ville.py : `construire(M)`
- casino_bati.py : `construire(M)`
- pnj.py : `generer(M, rp_assets)` → retourne (fonctions: dict nom -> liste de commandes, dec: liste (x, z, cmd)) ; écrit les skins dans rp_assets (dossier assets/ du resource pack). Le moteur appelle `function casino:pnj/seconde` chaque seconde.
- moteur.py + datapack.py : assemblent tout, écrivent les structures (.nbt) et la pose progressive.
