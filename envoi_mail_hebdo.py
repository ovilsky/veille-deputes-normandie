#!/usr/bin/env python3
"""
Envoie le mail hebdomadaire « La semaine de vos députés » (deux éditions)
préparé par digest_hebdo.py.

Lancé chaque dimanche par .github/workflows/mail-hebdo.yml. Tout ce qui est
personnel ou secret (serveur d'envoi, mot de passe, adresses des
destinataires) vient de variables d'environnement alimentées par les
« secrets » du dépôt GitHub : rien de tout cela n'est écrit dans le dépôt,
qui est public.

Variables attendues :
  SMTP_HOST, SMTP_PORT (587 par défaut, STARTTLS ; 465 = SSL direct)
  SMTP_USER, SMTP_PASSWORD
  MAIL_FROM                adresse d'expédition
  MAIL_DEST_BASSE          destinataires Basse-Normandie, séparés par des virgules
  MAIL_DEST_HAUTE          destinataires Haute-Normandie, séparés par des virgules
  MAIL_TEST                (mode --test) adresse(s) qui reçoivent les deux éditions

Les destinataires sont mis en copie cachée : aucun ne voit les adresses
des autres.

Usage :
    python3 envoi_mail_hebdo.py           # envoi réel aux deux listes
    python3 envoi_mail_hebdo.py --test    # les deux éditions à MAIL_TEST seulement
"""

import argparse
import html
import os
import re
import smtplib
import ssl
import sys
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

EDITIONS = {
    "basse-normandie": "MAIL_DEST_BASSE",
    "haute-normandie": "MAIL_DEST_HAUTE",
}


def adresses(valeur):
    return [a.strip() for a in re.split(r"[,;\n]", valeur or "") if a.strip()]


def texte_brut(page_html):
    """Version texte du mail, pour les messageries qui n'affichent pas le HTML."""
    corps = re.search(r"<body[^>]*>(.*)</body>", page_html, re.S)
    t = corps.group(1) if corps else page_html
    t = re.sub(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', r"\2 (\1)", t, flags=re.S)
    t = re.sub(r"<(br|/tr|/h2|/div|/p)[^>]*>", "\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def construire(slug, expediteur, destinataires):
    with open(f"digest-{slug}.html", encoding="utf-8") as f:
        page = f.read()
    with open(f"digest-{slug}.sujet.txt", encoding="utf-8") as f:
        sujet = f.read().strip()
    msg = EmailMessage()
    msg["Subject"] = sujet
    msg["From"] = expediteur
    msg["To"] = expediteur            # les vrais destinataires sont en Cci
    msg["Bcc"] = ", ".join(destinataires)
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=expediteur.split("@")[-1])
    msg.set_content(texte_brut(page))
    msg.add_alternative(page, subtype="html")
    return msg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true", help="envoyer les deux éditions à MAIL_TEST seulement")
    args = ap.parse_args()

    env = os.environ
    manquants = [v for v in ("SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "MAIL_FROM") if not env.get(v)]
    if args.test and not env.get("MAIL_TEST"):
        manquants.append("MAIL_TEST")
    if manquants:
        sys.exit(f"Envoi impossible : secret(s) GitHub manquant(s) : {', '.join(manquants)}. "
                 f"Voir Settings → Secrets and variables → Actions.")

    port = int(env.get("SMTP_PORT") or 587)
    envois = []
    for slug, var in EDITIONS.items():
        dest = adresses(env.get("MAIL_TEST")) if args.test else adresses(env.get(var))
        if not dest:
            print(f"! Aucune adresse pour l'édition {slug} ({var} vide) : édition non envoyée.", file=sys.stderr)
            continue
        envois.append((slug, construire(slug, env["MAIL_FROM"], dest), dest))
    if not envois:
        sys.exit("Aucune édition à envoyer.")

    contexte = ssl.create_default_context()
    if port == 465:
        serveur = smtplib.SMTP_SSL(env["SMTP_HOST"], port, context=contexte, timeout=60)
    else:
        serveur = smtplib.SMTP(env["SMTP_HOST"], port, timeout=60)
        serveur.starttls(context=contexte)
    with serveur:
        serveur.login(env["SMTP_USER"], env["SMTP_PASSWORD"])
        for slug, msg, dest in envois:
            serveur.send_message(msg)
            print(f"✓ {slug} envoyé à {len(dest)} destinataire(s){' (mode test)' if args.test else ''} — {msg['Subject']}")


if __name__ == "__main__":
    main()
