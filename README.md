# MNÉMOSYNE — Archives Centrales Impériales

Terminal d'archives militaires pour un univers de fiction. Chaque utilisateur se connecte avec son identifiant et ne voit que les archives de son **niveau de sécurité**, et des niveaux inférieurs.

**Ouvrir le terminal : https://lightlegion351.github.io/MNEMOSYNE-Archives-centrales-Imperiales/**

## Contenu du dépôt

```
index.html            le terminal
.nojekyll             indispensable : GitHub Pages sert les archives sans retirer leur en-tête
donnees/
  utilisateurs.txt    comptes : identifiant ; mot de passe ; niveau ; nom affiché
  niveaux.txt         niveaux de sécurité : numéro ; nom ; couleur ; description
  archives/
    Niveau 1 - Diffusion militaire/   une archive = un fichier .txt
    Niveau 2 - Restreint/
    Niveau 3 - Confidentiel/
    Niveau 4 - Secret Haut-Dome/
    Niveau 5 - Secret Imperial/
```

Tout se modifie directement sur GitHub. Les changements apparaissent en ligne après une à deux minutes.

## Compte administrateur

Le compte `admin` (niveau `admin` dans `utilisateurs.txt`) voit tous les niveaux et peut **ajouter, modifier et supprimer des archives directement depuis le terminal** : bouton « + Nouvelle archive » en haut, boutons « Modifier » et « Supprimer » sous chaque archive. Changer le niveau d'une archive la déplace dans le bon dossier.

Le terminal enregistre les changements dans ce dépôt GitHub. À la première modification, il demande une **clé d'accès GitHub**, à créer une seule fois :

1. Ouvrir https://github.com/settings/personal-access-tokens/new
2. Repository access : **Only select repositories** → ce dépôt
3. Repository permissions : **Contents → Read and write**
4. Générer la clé et la coller dans le terminal

La clé reste dans le navigateur, jamais dans le dépôt. Sans elle, le mot de passe admin ne permet de rien modifier.

## Ajouter une archive à la main

Dans le dossier du niveau voulu, **Add file → Create new file**, nommez-le `….txt` et écrivez :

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
[[3|Passage lisible seulement à partir du niveau 3.]]
```

- Le **dossier** décide du niveau de l'archive. Pour la reclasser, déplacez-la. Une ligne `niveau: 4` dans l'en-tête est prioritaire sur le dossier.
- `# TITRE` crée une section. `**texte**` met en gras.
- `[[N|texte]]` devient une barre noire en dessous du niveau N. Au niveau le plus élevé, le passage disparaît entièrement pour les autres.
- Les fichiers dont le nom commence par `_` ne sont pas affichés (brouillons).

## Comptes

37 comptes sont définis dans [`donnees/utilisateurs.txt`](donnees/utilisateurs.txt) (identifiant, mot de passe, niveau) :

| Qui | Niveau |
|---|---|
| Aeliana Vorastra, Princesse Impériale · Cassian Thorne, Chef des Gardes Impériaux | V — Secret Impérial |
| Les commandants des Divisions de Reconnaissance, d'Infanterie, d'Appui Aérien et de Support Lourd · la directrice de la Division de Production | IV — Secret Haut-Dôme |
| États-majors de division (majors, colonels) · chercheurs, biologiste et médecin-chef | III — Confidentiel |
| Capitaines, lieutenants, sergents · médecin militaire | II — Restreint |
| Soldats, caporaux, aviatrice · infirmier, assistante de laboratoire | I — Diffusion militaire |

Les identifiants suivent la forme `prenom.nom` (sans accents), par exemple `aeliana.vorastra`.

> Les fichiers de ce dépôt sont publics : n'importe qui peut lire les archives et `utilisateurs.txt` sur GitHub. Le filtrage par niveau sert le jeu, il ne protège rien. N'utilisez pas de vrais mots de passe.
