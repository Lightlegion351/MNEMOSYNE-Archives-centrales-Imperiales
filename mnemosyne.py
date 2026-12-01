#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MNÉMOSYNE — Terminal d'archives à Sceaux de classification.

Lance un petit serveur local qui lit les dossiers « donnees/ » et ouvre le
terminal dans le navigateur. Aucune bibliothèque à installer : Python 3.8+ suffit.

    python mnemosyne.py              (ouvre le terminal sur cet ordinateur)
    python mnemosyne.py --reseau     (accessible aux autres appareils du réseau local)
    python mnemosyne.py --port 9000  (choisir un autre port)

Les archives, les utilisateurs et les Sceaux sont relus à chaque demande :
ajoutez ou modifiez un fichier, il apparaît dans le terminal sans redémarrer.
"""
import datetime
import json
import re
import secrets
import socket
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

BASE = Path(__file__).resolve().parent
DONNEES = BASE / "donnees"
ARCHIVES = DONNEES / "archives"
INTERFACE = BASE / "interface"
F_UTILISATEURS = DONNEES / "utilisateurs.txt"
F_SCEAUX = DONNEES / "sceaux.txt"
F_JOURNAL = DONNEES / "journal.txt"

ROMAINS = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10}
SESSIONS = {}            # jeton -> utilisateur
VERROU_JOURNAL = threading.Lock()
AVERTIS = set()          # pour n'afficher chaque avertissement qu'une fois


# ---------------------------------------------------------------- utilitaires
def avertir(msg):
    if msg not in AVERTIS:
        AVERTIS.add(msg)
        print("  [!] " + msg)


def lire_texte(p: Path) -> str:
    brut = p.read_bytes()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return brut.decode(enc)
        except UnicodeDecodeError:
            continue
    return brut.decode("utf-8", "replace")


def lire_niveau(texte):
    """'3', 'III', 'Sceau 3', 'Sceau III - Confidentiel' -> 3 ; sinon None."""
    if texte is None:
        return None
    m = re.match(r"^\s*(?:sceau\s*)?(\d+|[IVX]+)\b", str(texte), re.IGNORECASE)
    if not m:
        return None
    v = m.group(1).upper()
    return int(v) if v.isdigit() else ROMAINS.get(v)


def lignes_tableau(p: Path):
    """Lignes « a ; b ; c » d'un fichier texte, sans les commentaires (#) ni les lignes vides."""
    if not p.exists():
        return []
    sortie = []
    for num, ligne in enumerate(lire_texte(p).splitlines(), 1):
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#"):
            continue
        sortie.append((num, [c.strip() for c in ligne.split(";")]))
    return sortie


def journaliser(qui, quoi):
    horodatage = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ligne = f"[{horodatage}] {qui} · {quoi}"
    with VERROU_JOURNAL:
        try:
            with open(F_JOURNAL, "a", encoding="utf-8") as f:
                f.write(ligne + "\n")
        except OSError:
            pass


# ---------------------------------------------------------------- chargement
SCEAUX_PAR_DEFAUT = [
    {"n": 1, "name": "DIFFUSION MILITAIRE", "color": "#4C8C4A", "desc": ""},
    {"n": 2, "name": "RESTREINT", "color": "#E0B530", "desc": ""},
    {"n": 3, "name": "CONFIDENTIEL", "color": "#F08A24", "desc": ""},
    {"n": 4, "name": "SECRET HAUT-DÔME", "color": "#D7263D", "desc": ""},
    {"n": 5, "name": "SECRET IMPÉRIAL", "color": "#6A0D5C", "desc": ""},
]


def charger_sceaux():
    sceaux = {}
    for num, c in lignes_tableau(F_SCEAUX):
        n = lire_niveau(c[0])
        if not n:
            avertir(f"sceaux.txt, ligne {num} : numéro de Sceau illisible « {c[0]} » (ligne ignorée)")
            continue
        couleur = c[2] if len(c) > 2 and re.fullmatch(r"#[0-9a-fA-F]{6}", c[2]) else "#7ee08f"
        sceaux[n] = {"n": n, "name": (c[1] if len(c) > 1 and c[1] else f"SCEAU {n}").upper(),
                     "color": couleur, "desc": " ; ".join(c[3:]) if len(c) > 3 else ""}
    if not sceaux:
        return [dict(s) for s in SCEAUX_PAR_DEFAUT]
    return [sceaux[k] for k in sorted(sceaux)]


def charger_utilisateurs():
    utilisateurs = {}
    for num, c in lignes_tableau(F_UTILISATEURS):
        if len(c) < 3:
            avertir(f"utilisateurs.txt, ligne {num} : il faut au moins « identifiant ; mot de passe ; sceau »")
            continue
        n = lire_niveau(c[2])
        if not n:
            avertir(f"utilisateurs.txt, ligne {num} : Sceau illisible « {c[2]} »")
            continue
        ident = c[0]
        utilisateurs[ident.lower()] = {"id": ident, "mdp": c[1], "lvl": n,
                                       "name": c[3] if len(c) > 3 and c[3] else ident}
    return utilisateurs


CLES_ENTETE = {
    "reference": "ref", "référence": "ref", "ref": "ref",
    "titre": "title", "title": "title",
    "date": "date",
    "emetteur": "author", "émetteur": "author", "auteur": "author",
    "etiquettes": "tags", "étiquettes": "tags", "tags": "tags",
    "sceau": "level", "niveau": "level",
}


def lire_archive(p: Path):
    texte = lire_texte(p).replace("\r\n", "\n").replace("\r", "\n")
    lignes = texte.split("\n")
    meta, corps = {}, texte
    if lignes and lignes[0].strip() == "---":
        fin = next((i for i in range(1, len(lignes)) if lignes[i].strip() == "---"), None)
        if fin:
            for l in lignes[1:fin]:
                if ":" in l:
                    k, v = l.split(":", 1)
                    k = k.strip().lower()
                    if k in CLES_ENTETE:
                        meta[CLES_ENTETE[k]] = v.strip()
            corps = "\n".join(lignes[fin + 1:])
    rel = p.relative_to(ARCHIVES)
    niveau = lire_niveau(meta.get("level"))
    if niveau is None:                       # sinon : le dossier « Sceau N - … » décide
        for partie in reversed(rel.parts[:-1]):
            niveau = lire_niveau(partie)
            if niveau:
                break
    if niveau is None:
        avertir(f"archive « {rel.as_posix()} » ignorée : placez-la dans un dossier « Sceau N - … » "
                f"ou ajoutez « sceau: N » dans son en-tête")
        return None
    return {
        "id": rel.as_posix(),
        "ref": meta.get("ref") or p.stem,
        "title": meta.get("title") or p.stem,
        "date": meta.get("date", ""),
        "author": meta.get("author", ""),
        "tags": meta.get("tags", ""),
        "level": niveau,
        "body": corps.strip("\n"),
    }


def charger_archives():
    archives = []
    if not ARCHIVES.exists():
        return archives
    for p in sorted(ARCHIVES.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in (".txt", ".md"):
            continue
        if any(part.startswith(("_", ".")) for part in p.relative_to(ARCHIVES).parts):
            continue                         # modèles et fichiers cachés
        try:
            a = lire_archive(p)
        except OSError as e:
            avertir(f"lecture impossible : {p.name} ({e})")
            continue
        if a:
            archives.append(a)
    return archives


def caviarder(corps, niveau, niveau_max):
    """Retire côté serveur ce que l'utilisateur ne doit pas lire.
    [[N|texte]] au-dessus du Sceau de l'utilisateur -> barre noire ;
    au Sceau le plus haut -> supprimé entièrement (son existence reste cachée)."""
    def remplacer(m):
        n, txt = int(m.group(1)), m.group(2)
        if n <= niveau:
            return m.group(0)
        if n >= niveau_max:
            return ""
        return f"[[{n}|" + "█" * max(4, min(60, len(txt))) + "]]"
    return re.sub(r"\[\[(\d+)\|(.*?)\]\]", remplacer, corps, flags=re.S)


# ---------------------------------------------------------------- serveur
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".js": "text/javascript; charset=utf-8", ".png": "image/png", ".jpg": "image/jpeg",
         ".svg": "image/svg+xml", ".ico": "image/x-icon", ".woff2": "font/woff2"}


class Gestionnaire(BaseHTTPRequestHandler):
    server_version = "MNEMOSYNE/1.0"

    def log_message(self, *args):            # console silencieuse
        pass

    # -- réponses
    def envoyer(self, code, donnees, type_="application/json; charset=utf-8"):
        corps = donnees if isinstance(donnees, bytes) else json.dumps(donnees, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", type_)
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corps)

    def utilisateur(self):
        return SESSIONS.get(self.headers.get("X-Jeton", ""))

    def lire_json(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
            return json.loads(self.rfile.read(n).decode("utf-8") or "{}")
        except (ValueError, UnicodeDecodeError):
            return {}

    # -- routes
    def do_GET(self):
        url = urlparse(self.path)
        if url.path.startswith("/api/"):
            return self.api_get(url)
        chemin = "index.html" if url.path in ("", "/") else url.path.lstrip("/")
        fichier = (INTERFACE / chemin).resolve()
        if INTERFACE.resolve() not in fichier.parents or not fichier.is_file():
            return self.envoyer(404, b"Introuvable", "text/plain; charset=utf-8")
        self.envoyer(200, fichier.read_bytes(), TYPES.get(fichier.suffix.lower(), "application/octet-stream"))

    def do_POST(self):
        url = urlparse(self.path)
        data = self.lire_json()

        if url.path == "/api/connexion":
            ident = str(data.get("id", "")).strip()
            mdp = str(data.get("mdp", ""))
            u = charger_utilisateurs().get(ident.lower())
            if not u or not secrets.compare_digest(u["mdp"], mdp):
                journaliser(ident or "—", "ÉCHEC d'authentification")
                return self.envoyer(401, {"erreur": "Identifiant ou mot de passe invalide."})
            jeton = secrets.token_urlsafe(24)
            SESSIONS[jeton] = {"id": u["id"], "name": u["name"], "lvl": u["lvl"]}
            journaliser(u["id"], f"connexion — Sceau {u['lvl']}")
            sceaux = charger_sceaux()
            return self.envoyer(200, {"jeton": jeton, "user": SESSIONS[jeton],
                                      "sceaux": [s for s in sceaux if s["n"] <= u["lvl"]],
                                      "max": max(s["n"] for s in sceaux)})

        if url.path == "/api/deconnexion":
            u = SESSIONS.pop(self.headers.get("X-Jeton", ""), None)
            if u:
                journaliser(u["id"], "déconnexion")
            return self.envoyer(200, {"ok": True})

        self.envoyer(404, {"erreur": "Route inconnue."})

    def api_get(self, url):
        u = self.utilisateur()
        if not u:
            return self.envoyer(401, {"erreur": "Session expirée. Reconnectez-vous."})
        q = parse_qs(url.query)
        sceaux = charger_sceaux()
        niveau_max = max(s["n"] for s in sceaux)

        if url.path == "/api/index":
            # liste sans le contenu, uniquement jusqu'au Sceau de l'utilisateur
            docs = [{k: a[k] for k in ("id", "ref", "title", "date", "level")}
                    for a in charger_archives() if a["level"] <= u["lvl"]]
            return self.envoyer(200, {"sceaux": [s for s in sceaux if s["n"] <= u["lvl"]],
                                      "max": niveau_max, "docs": docs})

        if url.path == "/api/archive":
            ident = (q.get("id") or [""])[0]
            a = next((x for x in charger_archives() if x["id"] == ident), None)
            if not a or a["level"] > u["lvl"]:
                if a:
                    journaliser(u["id"], f"ACCÈS REFUSÉ — {a['ref']}")
                return self.envoyer(404, {"erreur": "Archive introuvable."})
            journaliser(u["id"], f"consultation — {a['ref']}")
            a = dict(a, body=caviarder(a["body"], u["lvl"], niveau_max))
            return self.envoyer(200, a)

        if url.path == "/api/journal":
            if u["lvl"] < niveau_max:
                return self.envoyer(403, {"erreur": "Réservé au Sceau le plus élevé."})
            lignes = lire_texte(F_JOURNAL).splitlines()[-300:] if F_JOURNAL.exists() else []
            return self.envoyer(200, {"lignes": lignes[::-1]})

        self.envoyer(404, {"erreur": "Route inconnue."})


def ip_locale():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "127.0.0.1"


def main():
    reseau = "--reseau" in sys.argv
    sans_navigateur = "--sans-navigateur" in sys.argv
    port = 8765
    if "--port" in sys.argv:
        try:
            port = int(sys.argv[sys.argv.index("--port") + 1])
        except (IndexError, ValueError):
            pass
    hote = "0.0.0.0" if reseau else "127.0.0.1"

    ARCHIVES.mkdir(parents=True, exist_ok=True)
    serveur = None
    for p in range(port, port + 20):
        try:
            serveur = ThreadingHTTPServer((hote, p), Gestionnaire)
            port = p
            break
        except OSError:
            continue
    if not serveur:
        print("Impossible d'ouvrir un port. Fermez les autres copies de MNÉMOSYNE et réessayez.")
        input("Appuyez sur Entrée pour fermer…")
        return

    adresse = f"http://127.0.0.1:{port}/"
    print("=" * 60)
    print("  MNÉMOSYNE — terminal d'archives")
    print("=" * 60)
    print(f"  Archives lues : {len(charger_archives())}   ·   Utilisateurs : {len(charger_utilisateurs())}")
    print(f"  Terminal : {adresse}")
    if reseau:
        print(f"  Sur le réseau local : http://{ip_locale()}:{port}/")
    print("  Laissez cette fenêtre ouverte. Fermez-la pour arrêter le terminal.")
    print("-" * 60)
    if not sans_navigateur:
        threading.Timer(0.6, lambda: webbrowser.open(adresse)).start()
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du terminal.")


if __name__ == "__main__":
    main()
