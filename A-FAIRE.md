# À faire — Veille des députés normands

## À faire

- [ ] Mail hebdomadaire « La semaine de vos députés » (2 éditions : Basse- et Haute-Normandie) — exemple généré par `digest_hebdo.py`, à faire valider par 3-4 journalistes
- [ ] Mail hebdo : choisir le compte d'envoi et renseigner les secrets GitHub (SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, MAIL_FROM, MAIL_DEST_BASSE, MAIL_DEST_HAUTE, MAIL_TEST), puis faire un envoi de test

- [ ] Votes : historique complet de la législature via les données ouvertes de l'AN (data.assemblee-nationale.fr) — nécessite une session dans l'environnement « veille-deputes-normandie »

## Fait

- [x] Assiduité : ne plus vider l'onglet quand NosDéputés.fr ne répond pas (réessais + reprise des valeurs précédentes + bandeau d'avertissement) — 25/09
- [x] Bandeau rouge en haut du dashboard : « Attention – outil en cours de développement… signaler toute incohérence à francois.hauville@francetv.fr » — 25/09
- [x] Vrais intitulés des propositions de loi et rapports (au lieu de « Proposition de loi n°… »), lus sur la page de chaque texte et mémorisés d'un run à l'autre — 03/12
- [x] Assiduité : correspondance par identifiant AN vérifiée (run du 03/12) — les 9 absents ne figurent pas du tout dans le flux NosDéputés.fr, ce n'est pas un problème de correspondance — 03/12
- [x] Onglet « À la une » (premier onglet) : sujets normands, rapporteurs, réponses du gouvernement, votes à rebours du groupe, votes finaux — filtres zone (Basse/Haute-Normandie) et période — 03/12
- [x] Assiduité : les 9 députés absents de NosDéputés.fr affichés « Non suivi par NosDéputés.fr », avec note explicative et lien vers leur fiche AN — 03/12
- [x] Page et mail aux couleurs ici Normandie (sans logo pour l'instant, bleu #0063F3 / #001ED3, titres en FranceTV Brown si installée sur le poste — police non hébergée, sa licence l'interdit) — 03/12
- [x] Fiche député (bouton « Fiche complète » sur chaque carte, adresse partageable #depute-PA…, imprimable) : chiffres clés, angles pour une interview, votes, questions, textes, rapports, vidéos — 04/12
- [x] Votes : seuls les votes finaux, motions et amendements de députés normands sont conservés ; 50 derniers votes lus par député ; historique gardé d'un run à l'autre (12 mois glissants) ; limites affichées dans l'onglet Votes, la fiche et « À la une » — 04/12
- [x] Robot quotidien : intègre les changements de main avant de pousser (un run du 04/12 avait perdu ses données après une fusion en cours de run) ; copie inutile de `update-daily.yml` supprimée — 04/12
- [x] Page « rangée » : en-tête compact, 7 onglets sur une ligne (Députés = liste ou carte, Textes = propositions + rapports, À propos en pied de page), cartes députés épurées (clic → fiche), listes par paquets de 20 — 07/12
- [x] Mail hebdo : préparé et envoyé chaque dimanche (semaine du lundi au dimanche), deux éditions, destinataires en copie cachée, mode test — 07/12
