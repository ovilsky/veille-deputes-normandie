#!/usr/bin/env python3
"""
Génère le mail hebdomadaire « La semaine de vos députés » à partir de
activite-data.json, en deux éditions :
  - Basse-Normandie : Calvados (14), Manche (50), Orne (61)
  - Haute-Normandie : Eure (27), Seine-Maritime (76)

Pensé pour des journalistes qui suivent surtout les députés par leurs
communiqués : le mail met en avant ce que les députés ne communiquent
généralement pas eux-mêmes — votes contre leur groupe, réponses du
gouvernement à leurs questions, votes finaux sur les textes de la semaine,
questions écrites touchant la Normandie, passages vidéo en séance.

Usage :
    python3 digest_hebdo.py                 # semaine se terminant à la date des données
    python3 digest_hebdo.py --fin 2026-11-29

Sortie : digest-basse-normandie.html et digest-haute-normandie.html
(HTML compatible messageries : tableaux + styles en ligne).
"""

import argparse
import html
import json
import re
import sys
import time
from datetime import date, datetime, timedelta

import fetch_activite_deputes as an

DASHBOARD_URL = "https://ovilsky.github.io/veille-deputes-normandie/"
CONTACT = "francois.hauville@francetv.fr"

EDITIONS = {
    "basse-normandie": {"titre": "Basse-Normandie", "depts": {"14": "Calvados", "50": "Manche", "61": "Orne"}},
    "haute-normandie": {"titre": "Haute-Normandie", "depts": {"27": "Eure", "76": "Seine-Maritime"}},
}

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]
DATE_FR_RE = re.compile(r"(\d{1,2})(?:er)?\s+(" + "|".join(MOIS) + r")\s+(\d{4})")

# Mots qui signalent un sujet normand dans un titre de question ou de texte.
MOTS_NORMANDS = [
    "normandie", "normand", "calvados", "manche", "orne", "eure", "seine-maritime",
    "caen", "rouen", "le havre", "cherbourg", "évreux", "evreux", "alençon", "saint-lô",
    "dieppe", "lisieux", "bayeux", "vernon", "fécamp", "granville", "avranches",
    "flamanville", "la hague", "penly", "paluel", "ganil", "lubrizol", "mont-saint-michel",
    "cidricole", "cidre", "camembert", "conchylic", "pêche", "lin ",
]


def parse_date_fr(s):
    m = DATE_FR_RE.search(s or "")
    if not m:
        return None
    return date(int(m.group(3)), MOIS.index(m.group(2)) + 1, int(m.group(1)))


def fmt_date(d):
    return f"{d.day}{'er' if d.day == 1 else ''} {MOIS[d.month - 1]}"


def est_normand(texte):
    t = (texte or "").lower()
    return any(m in t for m in MOTS_NORMANDS)


_titres_cache = {}


def vrai_titre(url, titre_generique):
    """Les listes de l'AN ne donnent souvent que « Proposition de loi n°2667 ».
    Le vrai intitulé figure sur la page du texte, sur une ligne de la forme
    « Proposition de loi visant à …, n° 2667 »."""
    if not re.match(r"^(Proposition|Rapport|Projet)[^,]*n°\s*\d+$", titre_generique or ""):
        return titre_generique
    if url in _titres_cache:
        return _titres_cache[url]
    titre = titre_generique
    try:
        soup = an.get(url)
        lignes = [l.strip() for l in soup.get_text("\n").split("\n") if l.strip()]
        candidats = [l for l in lignes
                     if re.match(r"^(Proposition|Rapport|Projet)", l) and re.search(r",\s*n°\s*\d+$", l)
                     and len(l) > len(titre_generique) + 10]
        if candidats:
            titre = re.sub(r",\s*n°\s*\d+$", "", max(candidats, key=len))
        time.sleep(an.REQUEST_DELAY)
    except Exception as e:
        print(f"  ! Titre introuvable pour {url} : {e}", file=sys.stderr)
    _titres_cache[url] = titre
    return titre


def collecter(data, edition, debut, fin):
    """Rassemble tout ce qui s'est passé entre debut et fin (inclus) pour
    les députés de l'édition."""
    deps = {pa: v for pa, v in data["deputes"].items() if v["dept"] in edition["depts"]}
    dans = lambda d: d is not None and debut <= d <= fin

    out = {"contre_groupe": [], "reponses": [], "questions": [], "textes": [],
           "videos": [], "scrutins": {}}
    for pa, v in deps.items():
        for x in v["votes"]:
            d = parse_date_fr(x["date"])
            if not dans(d):
                continue
            s = out["scrutins"].setdefault(x["url"], {"objet": x["objet"], "date": d,
                                                      "resultat": x["resultat"], "type_vote": x.get("type_vote"),
                                                      "positions": {}})
            s["positions"][pa] = x["position"]
            if x.get("conforme_groupe") is False:
                out["contre_groupe"].append((v, x, d))
        for q in v["questions"]:
            rep = re.match(r"Réponse publiée le (.+)", q.get("statut") or "")
            if rep and dans(parse_date_fr(rep.group(1))):
                out["reponses"].append((v, q, parse_date_fr(rep.group(1))))
            elif dans(parse_date_fr(q["date"])):
                out["questions"].append((v, q, parse_date_fr(q["date"])))
        for cat in ("propositions", "rapports"):
            for t in v[cat]:
                d = parse_date_fr(t["date"])
                if dans(d):
                    out["textes"].append((v, t, d, cat))
        for iv in v["interventions"]:
            d = parse_date_fr(iv["date"])
            if dans(d):
                out["videos"].append((v, iv, d))
    # Les pages de l'AN listent parfois deux fois le même élément (même
    # question, même séance vidéo à deux minutages) : on dédoublonne.
    for cle, ident in (("questions", lambda t: (t[0]["nom"], t[1]["titre"])),
                       ("reponses", lambda t: (t[0]["nom"], t[1]["titre"])),
                       ("videos", lambda t: (t[0]["nom"], t[2], " ".join(t[1]["titre"].split())))):
        vus, uniques = set(), []
        for t in out[cle]:
            if ident(t) not in vus:
                vus.add(ident(t))
                uniques.append(t)
        out[cle] = uniques
    return deps, out


def scrutins_marquants(scrutins):
    """Votes finaux sur un texte et motions (censure, rejet) : ce qui fait
    l'actualité. Les amendements sont laissés de côté."""
    def est_final(s):
        if s.get("type_vote"):
            return s["type_vote"] == "final"
        return re.search(r"sur l'ensemble|motion de (censure|rejet)|déclaration du Gouvernement", s["objet"], re.I)
    retenus = [(u, s) for u, s in scrutins.items() if est_final(s)]
    return sorted(retenus, key=lambda us: us[1]["date"], reverse=True)


def objet_court(objet):
    o = re.sub(r"^Scrutin public n°\s*\d+\s+sur\s+", "", objet).rstrip(".")
    return o[0].upper() + o[1:]


# ---------- Rendu HTML (compatible messageries) ----------

# Couleurs ici Normandie (bleu #0063F3, bleu foncé #001ED3, noir) ; Pour /
# Contre / Abstention gardent des couleurs de sens, indépendantes de la marque.
C = {"marine": "#001ED3", "ocre": "#0063F3", "noir": "#000000", "rouge": "#C62828", "encre": "#0B0B0F",
     "gris": "#545B69", "ligne": "#D9DFEA", "fond": "#F3F5F9", "blanc": "#ffffff",
     "pour": "#2e6b3a", "contre": "#C62828", "abst": "#A86F0A"}
POLICE = "'FranceTV Brown',Arial,Helvetica,sans-serif"
POS_COUL = {"Pour": C["pour"], "Contre": C["contre"], "Abstention": C["abst"]}
e = html.escape


def lien(url, texte):
    return f'<a href="{e(url)}" style="color:{C["marine"]};">{texte}</a>'


def qui(v):
    return f'<b>{e(v["nom"])}</b> <span style="color:{C["gris"]};">({e(v["groupe"])}, {e(v["circo"])})</span>'


def section(titre, intro, items_html):
    if not items_html:
        return ""
    lis = "".join(f'<tr><td style="padding:8px 0;border-top:1px solid {C["ligne"]};font-size:15px;line-height:1.45;">{i}</td></tr>'
                  for i in items_html)
    intro_html = f'<p style="margin:2px 0 6px;color:{C["gris"]};font-size:13px;">{intro}</p>' if intro else ""
    return (f'<tr><td style="padding:22px 28px 4px;">'
            f'<h2 style="margin:0;font-family:{POLICE};font-weight:bold;font-size:19px;color:{C["noir"]};'
            f'border-left:4px solid {C["ocre"]};padding-left:10px;">{titre}</h2>{intro_html}'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{lis}</table></td></tr>')


def badge_pos(p):
    coul = POS_COUL.get(p, C["gris"])
    return f'<span style="color:{coul};font-weight:bold;">{e(p)}</span>'


def rendre(edition, deps, out, debut, fin, details_scrutins):
    # 1. À retenir
    retenir = []
    for v, x, d in out["contre_groupe"]:
        if re.search(r"sur l'ensemble|motion", x["objet"], re.I):
            retenir.append(f'🔀 {qui(v)} a voté <b>{e(x["position"].lower())}</b>, à rebours de son groupe, '
                           f'sur {e(objet_court(x["objet"])[0].lower() + objet_court(x["objet"])[1:])} — {lien(x["url"], "scrutin")}')
    for v, q, d in out["reponses"]:
        retenir.append(f'📩 Le gouvernement a répondu le {fmt_date(d)} à {qui(v)} : '
                       f'« {e(q["titre"])} » — {lien(q["url"], "lire la réponse")}')
    for v, q, d in out["questions"]:
        if est_normand(q["titre"]):
            retenir.append(f'📍 {qui(v)} interpelle le gouvernement sur un sujet normand : '
                           f'« {e(q["titre"])} » — {lien(q["url"], "lire la question")}')
    for v, t, d, cat in out["textes"]:
        if cat == "propositions":
            retenir.append(f'📝 {qui(v)} a déposé une proposition le {fmt_date(d)} : '
                           f'« {e(t["titre_complet"])} » — {lien(t["url"], "lire le texte")}')

    # 2. Votes marquants : positions de chaque député de l'édition
    votes_html = []
    for url, s in scrutins_marquants(out["scrutins"])[:6]:
        positions = dict(s["positions"])
        votes_by_name = details_scrutins.get(url) or {}
        for pa, v in deps.items():
            p = votes_by_name.get(an.normalize_name(v["nom"]))
            if p and pa not in positions:
                positions[pa] = p
        par_pos = {}
        for pa, p in positions.items():
            par_pos.setdefault(p, []).append(deps[pa]["nom"])
        lignes = " · ".join(f'{badge_pos(p)} : {e(", ".join(sorted(noms)))}'
                            for p, noms in sorted(par_pos.items(), key=lambda kv: ["Pour", "Contre", "Abstention"].index(kv[0]) if kv[0] in ("Pour", "Contre", "Abstention") else 9))
        resultat = f' — <b>{e(s["resultat"])}</b>' if s["resultat"] else ""
        votes_html.append(f'<b>{e(objet_court(s["objet"]))}</b>{resultat} ({fmt_date(s["date"])}, {lien(url, "détail")})'
                          f'<br><span style="font-size:14px;">{lignes or "Aucun député de la zone n’a pris part au vote."}</span>')

    # 3. Questions écrites de la semaine
    questions_html = [f'{qui(v)} — « {e(q["titre"])} » '
                      f'<span style="color:{C["gris"]};">({e(q["rubrique"] or "")})</span> {lien(q["url"], "→")}'
                      + (' <span style="background:#E3EDFE;color:#001ED3;padding:1px 5px;font-size:12px;">sujet normand</span>' if est_normand(q["titre"]) else "")
                      for v, q, d in sorted(out["questions"], key=lambda t: t[2], reverse=True)]

    # 4. Textes et rapports
    # (les propositions de loi figurent déjà dans « À retenir »)
    textes_html = [f'{qui(v)} — « {e(t["titre_complet"])} » ({fmt_date(d)}) {lien(t["url"], "→")}'
                   for v, t, d, cat in sorted(out["textes"], key=lambda t: t[2], reverse=True)
                   if cat == "rapports"]

    # 5. Vidéos
    videos_html = [f'🎥 {qui(v)} — {fmt_date(d)} : {e(" ".join(iv["titre"].split())[:160])} {lien(iv["url"], "voir le passage")}'
                   for v, iv, d in sorted(out["videos"], key=lambda t: t[2], reverse=True)]

    nb_contre = len(out["contre_groupe"])
    contre_note = (f"Au total cette semaine, {nb_contre} vote(s) de députés de la zone à rebours de leur groupe "
                   f"(amendements compris) — détail dans l’outil.") if nb_contre else ""

    zone = ", ".join(edition["depts"].values())
    corps = "".join([
        section("À retenir", "Ce que les communiqués ne disent pas forcément.", retenir),
        section("Les votes de la semaine", "Votes finaux et motions — position de chaque député de la zone.", votes_html),
        section("Questions au gouvernement", "Posées cette semaine.", questions_html),
        section("Rapports publiés", "", textes_html),
        section("Dans l’hémicycle, en vidéo", "Lien direct vers le passage, minutage compris — utile pour le montage.", videos_html),
    ])
    if not corps:
        corps = section("Semaine calme", "", ["Aucune activité relevée pour les députés de la zone cette semaine."])

    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>La semaine de vos députés — {e(edition["titre"])}</title></head>
<body style="margin:0;padding:0;background:{C["fond"]};">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{C["fond"]};"><tr><td align="center" style="padding:16px 8px;">
<table role="presentation" width="640" cellpadding="0" cellspacing="0" style="max-width:640px;width:100%;background:{C["blanc"]};font-family:Arial,Helvetica,sans-serif;color:{C["encre"]};">
<tr><td style="background:{C["blanc"]};padding:22px 28px;border-bottom:4px solid {C["ocre"]};">
  <div style="font-size:12px;letter-spacing:2px;text-transform:uppercase;color:{C["marine"]};">Veille parlementaire · {e(edition["titre"])}</div>
  <div style="font-family:{POLICE};font-weight:900;font-size:26px;color:{C["noir"]};margin-top:6px;">La semaine de vos députés</div>
  <div style="font-size:14px;color:{C["gris"]};margin-top:6px;">Du {fmt_date(debut)} au {fmt_date(fin)} {fin.year} · {len(deps)} députés · {e(zone)}</div>
</td></tr>
{corps}
<tr><td style="padding:14px 28px 4px;font-size:13px;color:{C["gris"]};">{contre_note}</td></tr>
<tr><td style="padding:18px 28px 24px;">
  <a href="{DASHBOARD_URL}" style="display:inline-block;background:{C["noir"]};color:#ffffff;text-decoration:none;padding:10px 18px;font-size:14px;">Ouvrir l’outil de veille complet</a>
</td></tr>
<tr><td style="background:#f8f4ea;padding:14px 28px;font-size:12px;color:{C["gris"]};line-height:1.5;">
  Données : Assemblée nationale (assemblee-nationale.fr), extraites automatiquement. Outil en cours de développement : vérifiez les informations avant publication via les liens fournis.
  Une erreur, une suggestion ? <a href="mailto:{CONTACT}" style="color:{C["gris"]};">{CONTACT}</a>
</td></tr>
</table></td></tr></table></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--donnees", default="activite-data.json")
    ap.add_argument("--fin", help="dernier jour inclus (AAAA-MM-JJ) ; défaut : veille de l'extraction")
    ap.add_argument("--jours", type=int, default=7)
    args = ap.parse_args()

    with open(args.donnees, encoding="utf-8") as f:
        data = json.load(f)
    fin = (date.fromisoformat(args.fin) if args.fin
           else datetime.fromisoformat(data["generated_at"]).date() - timedelta(days=1))
    debut = fin - timedelta(days=args.jours - 1)
    print(f"Semaine du {debut} au {fin}")

    details_scrutins = {}
    for slug, edition in EDITIONS.items():
        deps, out = collecter(data, edition, debut, fin)
        for v, t, d, cat in out["textes"]:
            t["titre_complet"] = vrai_titre(t["url"], t["titre"])
        # Position de TOUS les députés de la zone sur les votes marquants (la
        # page perso de chaque député ne liste que ses 10 derniers votes).
        for url, s in scrutins_marquants(out["scrutins"])[:6]:
            if url not in details_scrutins:
                _, details_scrutins[url] = an.fetch_scrutin_detail(url)
        page = rendre(edition, deps, out, debut, fin, details_scrutins)
        chemin = f"digest-{slug}.html"
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(page)
        # Objet du mail, lu par envoi_mail_hebdo.py
        with open(f"digest-{slug}.sujet.txt", "w", encoding="utf-8") as f:
            f.write(f"La semaine de vos députés — {edition['titre']} — "
                    f"du {fmt_date(debut)} au {fmt_date(fin)} {fin.year}")
        print(f"✓ {chemin} — {len(out['scrutins'])} scrutins, {len(out['questions'])} questions, "
              f"{len(out['reponses'])} réponses, {len(out['textes'])} textes, {len(out['videos'])} vidéos")


if __name__ == "__main__":
    main()
