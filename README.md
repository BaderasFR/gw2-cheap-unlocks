# Le Dénicheur · Guild Wars 2

🇫🇷 Français · [🇬🇧 English](README.en.md)

> Trouvez les déblocages les moins chers de votre compte Guild Wars 2, et gardez vos objets de valeur pour ce qui compte vraiment.

Un outil qui se connecte à votre compte **Guild Wars 2** (via une clé API en lecture seule) et vous indique, parmi les déblocages que vous ne possédez pas encore, **lesquels s'obtiennent rapidement ou pour pas cher**.

## Pourquoi

Certains objets, comme le **Déverrouillage de garde-robe garanti** (*Guaranteed Wardrobe Unlock* en anglais), servent à débloquer des apparences. Les utiliser sur une apparence qu'on peut obtenir pour quelques pièces d'argent est dommage : mieux vaut les garder pour les apparences rares. Le Dénicheur vous montre le chemin le moins coûteux pour chaque déblocage manquant, afin de compléter votre collection sans gaspiller. C'est aussi un moyen de préparer votre collection à l'avance, en vue d'un éventuel futur panthéon si la série en propose un.

## Ce qu'il analyse

- Apparences d'armes et d'armures, minis, teintures, planeurs, finishers, tenues, apparences de montures, **courriers (mail carriers)** et **babioles (novelties)**.
- Pour chaque déblocage manquant, il compare **l'achat direct au Comptoir** et **le coût de fabrication** (ingrédients achetés au Comptoir, y compris les intermédiaires), puis garde l'option la moins chère.
- **Récompenses de succès** : les déblocages offerts par des succès que vous n'avez pas terminés, classés du plus avancé au moins avancé, avec la condition à remplir, la progression et, si l'objet existe au Comptoir, son prix d'achat.

Le résultat est un **rapport visuel** `gw2_cheap_unlocks_report.html` (cartes, onglets, recherche, filtres, tri), qui s'ouvre dans votre navigateur.

## Installation

1. Installez **Python 3.8 ou plus récent** depuis [python.org](https://www.python.org/downloads/). Sous Windows, cochez **« Add Python to PATH »** pendant l'installation.
2. Téléchargez `gw2_cheap_unlocks.py` et placez-le par exemple sur votre bureau.
3. Aucune autre installation n'est nécessaire.

## Créer votre clé API

1. Connectez-vous sur [account.arena.net](https://account.arena.net) → **Applications** → **Nouvelle clé**.
2. Donnez-lui un nom (par exemple « Dénicheur »).
3. Cochez uniquement les permissions **`account`**, **`unlocks`** et **`progression`** (cette dernière sert à lire vos succès ; sans elle, l'outil fonctionne mais ignore les récompenses de succès).
4. Copiez la clé générée.

## Utilisation

Ouvrez un terminal (PowerShell ou Invite de commandes) dans le dossier du script, puis :

```
python gw2_cheap_unlocks.py VOTRE_CLE_API
```

Le premier passage prend quelques minutes (chargement des objets, prix, recettes et succès) ; les suivants sont bien plus rapides grâce au cache local. Le rapport s'ouvre ensuite dans votre navigateur. Pour l'avoir en anglais, avec les liens vers le wiki anglais : ajoutez `--lang en`.

### Options

| Option | Effet |
|---|---|
| `--lang fr` / `--lang en` | Langue des noms d'objets, de l'interface et du wiki (`fr` par défaut ; `en` renvoie vers le [wiki anglais](https://wiki.guildwars2.com/)) |
| `--max-gold 5` | N'affiche que ce qui coûte au plus 5 pièces d'or (sans cette option : aucune limite) |
| `--csv` | Écrit aussi les fichiers CSV (voir ci-dessous) |
| `--refresh` | Ignore et reconstruit le cache local (voir ci-dessous) |
| `--no-open` | N'ouvre pas le rapport automatiquement |

L'ancien nom `--max-or` fonctionne toujours.

Vous pouvez aussi stocker la clé dans une variable d'environnement au lieu de la taper :

```
$env:GW2_API_KEY="VOTRE_CLE_API"      # PowerShell
python gw2_cheap_unlocks.py
```

## Cache local

Pour que les lancements suivants soient bien plus rapides, l'outil garde en cache les données qui changent rarement : objets, recettes, apparences et succès. Elles sont enregistrées dans un fichier `gw2_cheap_unlocks_cache_fr.json` (ou `_en.json`) **à côté du script**.

- Le **premier lancement** est le plus long ; ensuite seuls les nouveaux éléments sont téléchargés.
- Les **prix du Comptoir ne sont jamais mis en cache** : ils sont toujours récupérés frais.
- Le cache est reconstruit automatiquement tous les **14 jours**, ou à la demande avec `--refresh`.
- Il ne contient **aucune donnée de votre compte** ni votre clé. Vous pouvez le supprimer sans risque.

## Recettes : code couleur

Les crafts sont proposés **même si vous n'avez pas la recette**, mais chaque carte indique clairement l'état :

- 🟢 **vert** : recettes connues, vous pouvez fabriquer l'objet (recette débloquée sur votre compte, ou apprise automatiquement) ;
- 🔴 **rouge** : « N recette(s) à débloquer » (l'objet lui-même ou un de ses composants). Si un craft avec vos recettes existe, son prix est affiché en dessous.

La case **« Recettes connues seulement »** recalcule les prix en n'utilisant que vos recettes : à chacun de choisir. Le niveau de métier n'est pas vérifié (le métier et le niveau requis sont indiqués sur la carte).

## Lien de chat

Chaque carte a un bouton **🔗 Copier le lien** : il copie le code de l'objet (du type `[&AgH1WgAA]`). Collez-le dans le chat du jeu pour retrouver l'objet, par exemple pour le chercher au Comptoir.

## Version Windows (.exe)

Sans installer Python : lancez **`LeDenicheur.exe`** par double-clic. L'outil vous demande la langue et votre clé API (collez-la avec un clic droit ; elle reste visible pendant la saisie, puis l'écran est effacé), puis ouvre le rapport. Le cache est créé à côté du `.exe`.

- Le fichier est à récupérer dans les **Releases** du dépôt GitHub.
- Windows ou votre antivirus peut afficher un avertissement sur un exécutable inconnu (courant avec les outils créés avec PyInstaller). Le code source complet est dans le dépôt : vous pouvez aussi simplement utiliser le script Python.
- **Mainteneur :** l'exécutable se construit avec `build_exe.bat` sur un PC Windows, ou automatiquement via GitHub (onglet *Actions* → *Build Windows exe*, ou en publiant un tag du type `v1.0.0`).

## Le rapport et les CSV

Par défaut, l'outil ne génère **que le rapport HTML**, le plus pratique à parcourir. Les CSV sont disponibles **à la demande** :

- **Depuis le rapport :** le bouton **⬇ CSV** exporte l'onglet affiché, avec vos filtres et votre tri.
- **Depuis la ligne de commande :** `--csv` écrit `gw2_cheap_unlocks.csv` (achat ou craft), `gw2_cheap_unlocks_achievement.csv` (récompenses de succès).

Chaque carte du rapport renvoie vers le wiki dans la langue choisie.

## Limites à connaître

- Les prix sont ceux du Comptoir **au moment du lancement** (prix d'achat immédiat).
- Les récompenses de succès ne sont pas chiffrées en or : l'outil mesure la progression. Les récompenses obtenues au hasard (coffres) et celles qui ne sont pas des objets (titres, maîtrises) ne sont pas listées.
- Les déblocages qui s'obtiennent autrement (boutique à gemmes, monnaies du portefeuille, événements…) ne sont pas couverts.
- Le coût de fabrication ignore les recettes qui demandent un ingrédient non achetable au Comptoir (objet lié au compte, vendeur, monnaie autre que les pièces).
- Le script vérifie si vous connaissez la recette (code couleur), mais pas votre niveau de métier : le métier et le niveau requis sont indiqués pour vous aider.
- Un succès marqué « Terminé » dont la récompense n'est pas débloquée peut être à récupérer dans votre courrier ou votre inventaire.

## Sécurité

- Le script **ne fait que lire** vos données et n'envoie votre clé qu'à l'API officielle (`api.guildwars2.com`). Le code est lisible en entier.
- Le rapport HTML et les CSV **ne contiennent jamais votre clé**.
- **Ne partagez jamais votre clé** dans un commentaire, un message Discord ou une capture d'écran. Si cela arrive, supprimez-la sur account.arena.net et créez-en une nouvelle.

## Problèmes fréquents

- **`python` n'est pas reconnu** : réinstallez Python en cochant « Add Python to PATH », ou essayez `py gw2_cheap_unlocks.py VOTRE_CLE_API`.
- **`Permission denied` sur un fichier** : il est ouvert dans Excel ou un navigateur. Le script écrit alors une copie horodatée ; vous pouvez aussi fermer le fichier et relancer.
- **Erreur API 401 ou 403** : la clé est incorrecte ou n'a pas les permissions `account`, `unlocks` et `progression`.
- **Un résultat vous semble faux** : exportez le CSV, relevez la colonne « ID objet » et signalez-le en précisant cet identifiant.

## Avertissement

Outil communautaire non officiel, non affilié à ArenaNet ni à NCSOFT. Guild Wars 2 est une marque de NCSOFT.
