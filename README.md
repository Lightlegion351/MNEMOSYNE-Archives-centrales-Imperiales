# MNÉMOSYNE — Archives centrales impériales

Terminal d'archives militaires pour un univers de fiction. Chaque utilisateur se connecte avec son identifiant et ne voit que les archives de son **Sceau** de classification, et des Sceaux inférieurs.

**Ouvrir le terminal : https://lightlegion351.github.io/MNEMOSYNE-Archives-centrales-Imperiales/**

## Contenu du dépôt

```
index.html            le terminal
.nojekyll             indispensable : GitHub Pages sert les archives sans retirer leur en-tête
donnees/
  utilisateurs.txt    comptes : identifiant ; mot de passe ; sceau ; nom affiché
  sceaux.txt          Sceaux : numéro ; nom ; couleur ; description
  archives/
    Sceau 1 - Diffusion militaire/   une archive = un fichier .txt
    Sceau 2 - Restreint/
    Sceau 3 - Confidentiel/
    Sceau 4 - Secret Haut-Dome/
    Sceau 5 - Secret Imperial/
```

Tout se modifie directement sur GitHub. Les changements apparaissent en ligne après une à deux minutes.

## Ajouter une archive

Dans le dossier du Sceau voulu, **Add file → Create new file**, nommez-le `….txt` et écrivez :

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
[[3|Passage lisible seulement à partir du Sceau 3.]]
```

- Le **dossier** décide du Sceau de l'archive. Pour la reclasser, déplacez-la. Une ligne `sceau: 4` dans l'en-tête est prioritaire sur le dossier.
- `# TITRE` crée une section. `**texte**` met en gras.
- `[[N|texte]]` devient une barre noire en dessous du Sceau N. Au Sceau le plus élevé, le passage disparaît entièrement pour les autres.
- Les fichiers dont le nom commence par `_` ne sont pas affichés (brouillons).

## Comptes d'exemple

| Identifiant | Mot de passe | Sceau |
|---|---|---|
| `recrue` | `plaines398` | I — Diffusion militaire |
| `varenne` | `heron-118` | II — Restreint |
| `orme` | `vigile-7` | III — Confidentiel |
| `directeur` | `aurum-xvii` | IV — Secret Haut-Dôme |
| `empereur` | `haut-dome` | V — Secret Impérial |

> Les fichiers de ce dépôt sont publics : n'importe qui peut lire les archives et `utilisateurs.txt` sur GitHub. Le filtrage par Sceau sert le jeu, il ne protège rien. N'utilisez pas de vrais mots de passe.
