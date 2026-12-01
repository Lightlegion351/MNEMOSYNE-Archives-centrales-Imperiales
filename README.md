# MNÉMOSYNE — Archives centrales impériales

Terminal d'archives militaires pour un univers de fiction : chaque utilisateur se connecte avec son identifiant et ne voit que les archives de son **Sceau** de classification, et des Sceaux inférieurs.

![Menu des Sceaux](docs/apercu-menu.png)

## Fonctionnement

- **Connexion par identifiant et mot de passe.** Les comptes sont dans `donnees/utilisateurs.txt`, chacun avec son Sceau.
- **Menu des Sceaux.** Seuls les Sceaux accessibles à l'utilisateur s'affichent. Les niveaux supérieurs n'apparaissent nulle part.
- **Archives = fichiers texte.** Une archive est un fichier `.txt` dans `donnees/archives/Sceau N - …/`. Le dossier décide du Sceau. Les fichiers sont relus en direct : pas besoin de redémarrer.
- **Caviardage.** `[[3|texte]]` n'est lisible qu'à partir du Sceau 3 et devient une barre noire en dessous. Au Sceau le plus élevé, le passage disparaît entièrement pour les autres.
- **Filtrage côté programme.** Les archives et passages interdits ne sont jamais envoyés au navigateur.
- **Journal d'audit.** Connexions, consultations et refus sont enregistrés dans `donnees/journal.txt`, consultable au Sceau le plus élevé.
- **Mode réseau local.** Chaque joueur peut ouvrir le terminal sur son propre appareil.

![Archive ouverte](docs/apercu-archive.png)

## Les Sceaux

| Sceau | Couleur | Nom |
|---|---|---|
| I | Vert | Diffusion militaire |
| II | Jaune | Restreint |
| III | Orange | Confidentiel |
| IV | Rouge | Secret Haut-Dôme |
| V | Violet | Secret Impérial |

Noms, couleurs et descriptions sont modifiables dans `donnees/sceaux.txt`.

## Version en ligne

Le terminal peut aussi s'ouvrir directement dans le navigateur, sans rien installer :

**https://lightlegion351.github.io/MNEMOSYNE-Archives-centrales-Imperiales/**

Dans ce mode, la page lit les fichiers du dépôt : modifier ou ajouter une archive sur GitHub la met à jour en ligne après une minute environ. Différences avec la version installée :
- pas de journal d'audit ;
- tout le contenu du dépôt reste lisible par une personne qui va fouiller les fichiers sur GitHub. Le filtrage par Sceau sert le jeu, il ne protège rien.

## Installation

1. Installez [Python 3](https://www.python.org/downloads/) (sous Windows, cochez **« Add python.exe to PATH »**). Aucune autre dépendance.
2. Téléchargez ce dépôt : bouton **Code → Download ZIP**, puis décompressez.
3. Lancez :
   - Windows : double-clic sur `Lancer MNEMOSYNE (Windows).bat`
   - Mac / Linux : `lancer-mac-linux.command` ou `python3 mnemosyne.py`

Le terminal s'ouvre dans le navigateur. Laissez la fenêtre noire ouverte pendant l'utilisation.

Options : `--reseau` (accessible sur le réseau local), `--port 9000`, `--sans-navigateur`.

## Comptes d'exemple

| Identifiant | Mot de passe | Sceau |
|---|---|---|
| `recrue` | `plaines398` | I |
| `varenne` | `heron-118` | II |
| `orme` | `vigile-7` | III |
| `directeur` | `aurum-xvii` | IV |
| `empereur` | `haut-dome` | V |

> Les mots de passe sont stockés en clair dans `donnees/utilisateurs.txt`. Ce logiciel est conçu pour le jeu et la fiction, pas pour protéger de vraies données.

## Écrire une archive

Copiez `donnees/archives/_MODELE - copiez-moi.txt` dans le dossier du Sceau voulu :

```
---
reference: EMP-MIS-413-002
titre: Rapport de mission — Escouade Héron
date: 413.01.15
emetteur: Sgt. A. Varenne
etiquettes: mission, Héron
---
# PREMIÈRE SECTION
Texte de l'archive, **en gras** si besoin.
[[3|Passage réservé au Sceau 3 et plus.]]
```

Les fichiers dont le nom commence par `_` ne sont jamais affichés.

Mode d'emploi complet : [`LISEZ-MOI.txt`](LISEZ-MOI.txt).

## Structure

```
mnemosyne.py          programme (serveur local, Python standard)
interface/index.html  interface du terminal
donnees/
  utilisateurs.txt    comptes
  sceaux.txt          Sceaux de classification
  archives/           une archive = un fichier .txt
```
