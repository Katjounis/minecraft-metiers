# Fin d'Industrie

Industrie est retiré du serveur (06/12/2026). Ce petit pack rembourse à chaque joueur tout ce qu'il y a payé, puis peut être retiré à son tour une fois que tout le monde est passé. Il dépend de Commerce (solde `c.ecus`, registre des noms, `commerce:spawner/donner`) et de Métiers (`m.id`, éclats `m.ecl`).

Les sources d'Industrie ne sont plus dans le dépôt (elles restent dans l'historique Git, avant le commit du 06/12/2026). `sources/tables_industrie.py` en garde une copie figée des tables, pour les prix.

## Ce qui est remboursé

| Achat | Remboursement |
|---|---|
| Machines | Prix d'achat plus toutes les améliorations payées, au prix plein (pas la moitié de la revente), éclats compris. La Carrière offerte à la création de l'île est déduite |
| Usines à spawner | En plus du prix de l'usine, le spawner est rendu en objet avec ses niveaux de vitesse et de quantité |
| Parcelles | Prix de l'anneau (50 000, 750 000 ou 6 M), plus les 5 éclats de l'anneau extérieur |
| Banque, Halle, rangs, Grands Œuvres | Prix payé et éclats |
| Laboratoire | Chaque niveau de brevet, et la recherche en cours si elle était payée mais pas finie |
| Tubes en or et en cristal | Prix par machine, compté sur les machines encore posées |
| Parts d'île achetées à un autre joueur | Prix payé plus les 5 % de taxe |
| Stock du Nexus | Repris au prix du Commerce d'avant (la moitié du prix de base d'Industrie) |
| Prêt en cours | Ce qui reste dû est retenu sur le remboursement (jamais en dessous de 0) |

Pas rendus : les machines déjà revendues (le joueur a touché la moitié à ce moment-là), les retraits payants du Nexus et la remise de 10 % du Marchand 50 (on rend le prix plein, c'est à l'avantage du joueur). Les gains faits avec Industrie restent acquis.

Le remboursement passe par le journal des Écus (`c.a_ind`) : il apparaît dans l'historique de la banque au nom d'Industrie.

## Marche à suivre sur la prod

1. **Industrie encore installé.** Déposer `industrie_fin.zip` dans `world/datapacks/` puis `/reload`.
2. `/function industrie_fin:releve` : le pack passe sur chaque île de l'Archipel (environ 4 secondes par île), note toutes les machines avec leur niveau et le spawner de chaque usine. Attendre le message « Relevé terminé ».
3. Retirer `industrie.zip` et **redémarrer** le serveur (la dimension de l'Archipel disparaît ; un joueur qui y était se retrouve au point d'apparition du monde).
4. `/function industrie_fin:ouvrir` : les joueurs connectés sont remboursés dans la seconde, les autres à leur prochaine connexion. Chacun reçoit un message avec le montant.
5. `/function industrie_fin:attente` liste les joueurs qui ont une île et n'ont pas encore été remboursés.
6. Quand la liste est vide : `/function industrie_fin:nettoyer` (supprime les scores `i.*` et le stockage d'Industrie), `/function industrie_fin:desinstaller`, puis retirer `industrie_fin.zip`.

Si l'étape 2 a été oubliée, les remboursements marchent quand même : les niveaux des machines sont déduits des scores du joueur. Avec 4 machines du même type ou plus, plusieurs répartitions de niveaux sont possibles et le pack prend la plus chère. Les spawners des usines, eux, ne peuvent pas être retrouvés : les admins reçoivent la liste des créatures, et rendent chaque spawner avec

```
/execute as <joueur> run function industrie_fin:admin_spawner {n:<numéro de la créature>,v:<vitesse 0-3>,q:<quantité 0-3>}
```

## Après le retrait

La case Industrie du menu G (Commerce) et du livre (Métiers) lance toujours `trigger industrie`. Tant que ce pack est installé, elle affiche au joueur ce qui lui a été remboursé. Le menu G de Commerce v18 l'annonce en gris « Industrie a fermé ». La case du livre de Métiers partira à la prochaine régénération de `metiers.zip` (ses sources sont en retard sur la prod, il ne faut pas le régénérer pour ça).

## Commandes

| Commande | Effet |
|---|---|
| `/function industrie_fin:version` | Version chargée |
| `/function industrie_fin:releve` | Relevé des machines de toutes les îles (Industrie encore installé) |
| `/function industrie_fin:ouvrir` | Lance les remboursements (`fermer` pour les suspendre) |
| `/function industrie_fin:attente` | Joueurs pas encore remboursés |
| `/function industrie_fin:admin_spawner {n:..,v:..,q:..}` | Rend un spawner à la main |
| `/function industrie_fin:nettoyer` | Supprime les scores et le stockage d'Industrie |
| `/function industrie_fin:desinstaller` | Supprime les scores du pack |

## Fichiers

| Fichier | Rôle |
|---|---|
| `industrie_fin.zip` | Le datapack |
| `sources/datapack.py` | Générateur (écrit `build/industrie_fin_datapack/` et le zip) |
| `sources/tables_industrie.py` | Copie figée des tables d'Industrie |
| `sources/verifier.py` | Contrôle statique du pack généré (`pip install nbtlib`) |

## À tester au labo avant la prod

Sur une copie du monde de prod (`installer.bat` la récupère), avec Industrie encore branché : `releve`, vérifier le nombre de machines annoncé, retirer Industrie, `lab-reload.bat complet`, `ouvrir`, et comparer le montant reçu avec ce qu'on a payé sur une île de test (une machine améliorée au niveau 3, une parcelle, la Banque, une usine à spawner).
