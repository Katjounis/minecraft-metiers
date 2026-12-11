# Casino

Datapack pour Minecraft Java 26.x, sans mod. Un casino dans sa propre dimension (`casino:casino`), où l'on joue les Écus du Commerce. Dépend de Commerce (scores `c.ecus`, `c.hudv`, registre `commerce:j`) et de Métiers (`m.id`).

## Entrée

Commerce > Plus > Casino, ou `/trigger casino`. On arrive dans une grande salle (moquette rouge à losanges, murs tendus de rouge et pilastres en chêne noir, plafond à caissons, lustres, colonnes de quartz). Le joueur passe en aventure dans le casino et revient en survie en sortant. La porte de sortie (sud) le ramène là où il était.

La salle se construit toute seule au premier chargement du pack (`#salle ca.ver`). Changer `VERSION` dans `sources/datapack.py` la fait reconstruire.

## Jeux

On clique sur une machine ou une table. La mise se choisit dans chaque fenêtre : 100, 1 000, 10 000, 100 000, 1 M ou 10 M Écus.

| Jeu | Où | Règle et gains |
|---|---|---|
| Machines à sous (12) | Mur ouest et îlot central | 3 rouleaux. Trois identiques : Baies x6, Pommes x10, Pastèques x20, Cloches x50, Diamants x150, 7 x250. Deux premiers identiques : x1 à x5. Mise maximale 1 M. Retour joueur environ 94 %. |
| Jackpot progressif | Podium central | 1 % de toutes les mises, plancher 1 M. 777 en gagne 1 %, 3 %, 10 %, 30 % ou 100 % selon la mise (100 à 1 M). |
| Roulette | Table centrale | Un seul 0. Couleur, parité, moitié : x2. Douzaine : x3. Numéro plein : x36. |
| Blackjack (2 tables) | Est | Sabot infini, le croupier tire jusqu'à 17, blackjack payé 3 pour 2, doubler sur les deux premières cartes. |
| Pile ou face | Comptoir nord | x1,95. Tapis : tout le solde d'un coup (500 M au plus). |
| Dés du Sept | Comptoir nord | Deux dés. Moins ou plus de 7 : x2,2. Pile 7 ou un double : x5,5. |
| Tickets à gratter | Comptoir nord | Trois symboles identiques : x1 à x200. Retour joueur environ 91 %. |

Les gains d'un million ou plus sont annoncés à tout le serveur. Le plus gros gain est affiché au mur est.

## Commandes utiles

- `/trigger casino set 3` : menu du casino (dans la salle).
- `/scoreboard players set #jack ca.t <n>` : régler le jackpot.
- `/function casino:salle/preparer` : reconstruire la salle et ses entités.
