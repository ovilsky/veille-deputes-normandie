# À faire — Veille des députés normands

## À faire

- [ ] Mail hebdomadaire « La semaine de vos députés » (2 éditions : Basse- et Haute-Normandie) — exemple généré par `digest_hebdo.py`, à faire valider par 3-4 journalistes
- [ ] Mail hebdo : envoi automatique chaque lundi (GitHub Actions + compte mail d'envoi à définir) et listes de destinataires par édition
- [ ] Récupérer les vrais titres des propositions de loi et rapports dans le script quotidien (72 propositions sur 79 n'ont qu'un titre « Proposition de loi n°… »)
- [ ] Assiduité : vérifier le résultat du run du 25/09 (correspondance par identifiant AN) — Borne, Bénard et Firmin Le Bodo sont-ils retrouvés ? (22/28 attendu)
- [ ] Assiduité : confirmer que les 6 autres absents (Bruneau, Liger, Chazé, Herouin-Léautey, Martin, Le Bourgeois) ne sont vraiment pas couverts par NosDéputés.fr
- [ ] Supprimer la copie inutile de `update-daily.yml` à la racine du dépôt (le vrai fichier est dans `.github/workflows/`)

## Fait

- [x] Assiduité : ne plus vider l'onglet quand NosDéputés.fr ne répond pas (réessais + reprise des valeurs précédentes + bandeau d'avertissement) — 25/09
- [x] Bandeau rouge en haut du dashboard : « Attention – outil en cours de développement… signaler toute incohérence à francois.hauville@francetv.fr » — 25/09
