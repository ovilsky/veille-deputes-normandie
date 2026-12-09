# À faire — Veille des députés normands

## Priorité

- [ ] **Passer aux données ouvertes de l'Assemblée** (data.assemblee-nationale.fr) : historique complet des votes depuis juillet 2024, collecte plus rapide et plus fiable, condition pour étendre l'outil à d'autres régions. À faire dans une nouvelle session ouverte dans l'environnement « veille-deputes-normandie » (accès réseau au site des données ouvertes). Rappel hebdomadaire programmé.

## À faire

- [ ] Mail hebdo : faire valider le format par 3-4 journalistes testeurs (mail de recrutement prêt)
- [ ] Mail hebdo : mettre les listes de destinataires définitives dans les secrets MAIL_DEST_BASSE et MAIL_DEST_HAUTE
- [ ] Hébergement interne : transmettre la note au service concerné (dépôt privé, serveur web avec contrôle d'accès, relais SMTP interne)
- [ ] Extension à d'autres régions : un fichier de configuration par région, puis une région pilote (après les données ouvertes)

### Préparer le passage de relais (indispensable avant un déploiement national)

- [ ] **Procédure simple pour gérer les destinataires de la newsletter**, utilisable sans compétence technique ni accès au dépôt. Aujourd'hui, ajouter ou retirer une adresse impose de modifier un secret GitHub. Piste la plus simple : une liste de diffusion interne par édition, gérée par chaque rédaction ; le robot n'envoie qu'à l'adresse de la liste. Rédiger ensuite une fiche pas à pas d'une page.
- [ ] **Brief pour un agent IA** (fichier `CLAUDE.md` à la racine du dépôt, lu automatiquement par Claude Code) : objectif de l'outil, architecture, rôle de chaque fichier, procédures courantes (vérifier un run, corriger une collecte, envoyer un mail de test, ajouter une région), pièges connus (historique des votes dans `activite-data.json`, licence de la police, homonymes, politesse envers le site de l'Assemblée, retards de GitHub) et règles de travail (tester avant de pousser, passer par des pull requests). But : qu'une autre personne puisse maintenir et faire évoluer l'outil avec un agent IA, sans dépendre de François.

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
- [x] Mail hebdo : compte Brevo configuré, secrets GitHub renseignés, envoi de test réussi — 07/12
