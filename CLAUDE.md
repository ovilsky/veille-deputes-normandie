# Veille des députés normands — brief pour un agent IA

Ce fichier est lu automatiquement par Claude Code au début de chaque session.
Il permet à n'importe qui de maintenir et faire évoluer l'outil avec un agent
IA, sans dépendre de la personne qui l'a créé. Mets-le à jour quand
l'architecture, une procédure ou une règle change.

## Avec qui tu travailles

- Les utilisateurs sont des **journalistes de la rédaction ici Normandie**
  (France Télévisions), web et télé, **non techniciens**. Réponds en français,
  simplement, sans jargon ; explique ce qu'une modification change pour
  l'utilisateur final.
- Ils gèrent le dépôt depuis **l'interface web de GitHub** (pas de git en
  ligne de commande). Pour qu'une modification soit en ligne, ils doivent
  fusionner une pull request : donne le lien et les clics (« Merge pull
  request » puis « Confirm merge »).
- Référent actuel : François Hauville (francois.hauville@francetv.fr).
- **Ne demande jamais un mot de passe, une clé ou un secret dans la
  conversation.** Les secrets se saisissent dans GitHub (Settings → Secrets
  and variables → Actions).
- Signale toujours les limites d'une donnée ou d'une fonction, clairement et
  là où le journaliste la voit : l'outil sert à publier, une erreur coûte cher.

## L'outil en bref

Suivi de l'activité des **28 députés de Normandie** (départements 14, 27, 50,
61, 76 ; 17e législature) à partir du site de l'Assemblée nationale (AN).

- **Une page web statique** (`index.html`), publiée par GitHub Pages
  (https://ovilsky.github.io/veille-deputes-normandie/), mise à jour chaque
  jour par un robot.
- **Une newsletter hebdomadaire** « La semaine de vos députés », en deux
  éditions (Basse-Normandie : 14, 50, 61 ; Haute-Normandie : 27, 76), envoyée
  le dimanche pour une lecture le lundi matin.
- Pas de base de données, pas de serveur applicatif : deux scripts Python
  planifiés et des fichiers.

## Fichiers

| Fichier | Rôle |
| --- | --- |
| `fetch_activite_deputes.py` | Collecte quotidienne : lit les pages AN de chaque député (questions, rapports, propositions, votes, vidéos) et l'indice NosDéputés.fr, écrit `activite-data.json` et réinjecte les données dans `index.html` |
| `activite-data.json` | Toutes les données. **Contient l'historique des votes** : il est relu à chaque collecte, ne jamais le perdre |
| `index.html` | La page (HTML/CSS/JS sans framework, Leaflet inliné). Les données y sont injectées entre `// __ACTIVITY_DATA_START__` et `// __ACTIVITY_DATA_END__` ; au chargement, la page tente aussi `fetch('activite-data.json')` |
| `digest_hebdo.py` | Génère les deux éditions du mail (`digest-<édition>.html` + `.sujet.txt`, ignorés par git) |
| `envoi_mail_hebdo.py` | Envoie les deux éditions par SMTP (destinataires en Cci, mode `--test`) |
| `carte-deputes-normandie-embed.html` | Carte + fiches à intégrer sur le site public de la rédaction (sans lien vers l'outil interne) |
| `.github/workflows/update-daily.yml` | Robot quotidien (cron `0 6 * * *`) : collecte puis commit des données sur `main` |
| `.github/workflows/mail-hebdo.yml` | Newsletter (cron `0 12 * * 0`, dimanche) ; lancement manuel en mode test par défaut |
| `.github/workflows/debug-scrutin.yml` | Diagnostic d'une page de scrutin (`--dump-scrutin` / `--debug-scrutin`) |
| `A-FAIRE.md` | Liste des tâches et priorités : **lis-la au début de chaque session** |
| `requirements.txt` | `requests`, `beautifulsoup4` |

## Données (`activite-data.json`)

Clés : `generated_at`, `votes_politique`, `assiduite_statut`, `sources`,
`note`, `deputes` (indexé par identifiant AN `PAxxxxxx`). Par député : `nom`,
`dept`, `circo`, `groupe`, `questions`, `rapports`, `propositions`, `votes`,
`interventions`, `assiduite`.

- Les dates sont en toutes lettres (« 24 novembre 2026 ») ;
  `parse_date_fr` (Python) et `parseFrenchDate` (JS) les lisent.
- Un vote : `date`, `objet`, `type_vote` (`final` ou `amendement normand`),
  `position` (Pour / Contre / Abstention), `resultat`, `url`,
  `conforme_groupe`, `detail_groupe`.

## Collecte : règles importantes

- **Votes conservés (choix de la rédaction)** : votes finaux sur un texte
  (y compris première partie du budget, vote unique sur une proposition de loi
  ou de résolution), motions, déclarations du gouvernement, **et** amendements
  déposés par un des 28 députés. Le reste (autres amendements, articles,
  procédure) est écarté par `type_vote()` **avant** d'ouvrir la page du
  scrutin. L'auteur d'un amendement est repéré dans l'intitulé par
  `auteurs_normands()` ; pour les noms partagés (`NOMS_HOMONYMES` : Martin,
  Brun), le prénom est exigé.
- **50 derniers votes lus par député** (`VOTES_MAX_PAGES = 5`), puis tri.
- **Historique** : les votes du run précédent sont repris
  (`votes_precedents()`, 12 mois glissants, depuis le 4 décembre 2026). Les
  scrutins déjà complétés ne sont pas rouverts.
- **Complétion croisée** : pour chaque nouveau scrutin, `fetch_scrutin_detail()`
  lit la page du scrutin et complète la position de tous les députés normands.
- **Intitulés des textes** : la page AN d'un texte porte son intitulé sur une
  ligne finissant par « , n° <numéro> » (`fetch_document_theme`) ; les
  intitulés déjà trouvés sont repris (`titres_connus()`).
- **NosDéputés.fr** : un seul appel au flux de synthèse, correspondance par
  `id_an` puis slug puis nom. Site lent (jusqu'à 60 s) : 4 essais, puis reprise
  des valeurs précédentes avec `assiduite_statut.a_jour = false` (bandeau dans
  la page). **9 députés n'y figurent pas** (vérifié) : c'est un manque de
  couverture, pas un bug.
- **Politesse envers l'AN** : 1,5 s entre deux requêtes, réessais sur 502/503
  (`get()`). Ne pas réduire. Une collecte dure environ 15 minutes.

## Page (`index.html`)

- Onglets (`VIEW_TABS`) : À la une · Députés (liste ou carte) · Votes ·
  Questions · Textes (propositions + rapports) · Vidéos · Assiduité ; « À
  propos » en pied de page. `ONGLET_PARENT` rattache les vues sans onglet
  (carte, fiche député…). `switchView()` affiche une vue.
- **À la une** (`renderUne`) : sujets normands (mots-clés
  `UNE_MOTS_NORMANDS`, recherche sans accents et par mots entiers), rapporteurs
  (`uneTypeRapport`, d'après l'adresse du rapport), réponses du gouvernement,
  votes à rebours du groupe, votes finaux, amendements des députés normands.
  Filtres zone et période (30 jours par défaut).
- **Fiche député** (`ouvrirFiche` / `renderFiche`) : adresse partageable
  `#depute-PAxxxxxx`, imprimable, chiffres clés + angles pour une interview.
- Listes par paquets de 20 (`chronoLimite`, `boutonPlus`).
- Encadré des limites des votes (`votesLimiteHtml`) affiché partout où il y a
  des votes : à garder à jour si la règle change.
- **Charte ici Normandie** : bleu `#0063F3`, bleu foncé `#001ED3`, noir ;
  couleurs en variables CSS sur `:root`. Pas de logo pour l'instant (choix de la
  rédaction). Titres en FranceTV Brown **seulement si la police est installée
  sur le poste** (`@font-face` en `local()`), texte en Figtree.
- Bandeau rouge « outil en cours de développement » en haut de page : à
  garder tant que l'outil est un prototype.

## Newsletter

- `digest_hebdo.py --fin AAAA-MM-JJ` : semaine de 7 jours finissant à cette
  date. Le workflow du dimanche prend la semaine du lundi au dimanche.
- Envoi via les secrets `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`,
  `SMTP_PASSWORD`, `MAIL_FROM`, `MAIL_DEST_BASSE`, `MAIL_DEST_HAUTE`,
  `MAIL_TEST`. Phase de test : service **Brevo** (`smtp-relay.brevo.com`, 587).
- Envoi de test : onglet Actions → « Mail hebdomadaire » → Run workflow, case
  test cochée → les deux éditions partent à `MAIL_TEST` seulement.

## Comment travailler

1. Lis `A-FAIRE.md`, puis l'état de `main` (`git fetch origin`).
2. Travaille sur une branche partie de `origin/main` ; le robot commite chaque
   jour sur `main` (`index.html`, `activite-data.json`).
3. **Teste avant de pousser** :
   - `python3 -m py_compile <fichier>` ; Python 3.11 doit fonctionner (pas de
     barre oblique inverse dans une expression de f-string). Si `pip` et
     `python3` ne correspondent pas, utilise `python3 -m pip install`.
   - Collecte sans réseau : simuler `main()` dans une copie du dossier en
     remplaçant `fetch_*` par des fonctions factices (vérifier qu'un 2e run ne
     perd ni ne duplique rien).
   - Page : Playwright avec Chromium (dans l'environnement cloud Claude Code :
     `executablePath: '/opt/pw-browsers/chromium'`), en appelant `switchView(...)`
     ; vérifier l'absence d'erreurs et de défilement horizontal à 390 px.
     Pour tester de nouvelles données, les injecter dans une **copie** de la
     page avec `inject_into_html()`.
   - Mail : générer les éditions, tester l'envoi avec un faux `smtplib.SMTP`.
   - Enregistre captures et fichiers de test dans un dossier temporaire,
     **jamais dans le dépôt**.
4. Commits clairs en français ; une pull request par sujet, avec une
   description qui dit ce que le journaliste verra et ce qui a été vérifié.
5. Après fusion d'une modification du script, propose de lancer le robot à la
   main (Actions → « Mise à jour quotidienne des données » → Run workflow) et
   vérifie le résultat : `gh api repos/ovilsky/veille-deputes-normandie/actions/...`
   (journal du job), puis le contenu de `activite-data.json` sur `main`.

## Pièges connus

- **Historique des votes** : il n'existe que dans `activite-data.json`. Ne
  jamais repartir d'un fichier vide.
- **Fusion pendant un run** : le workflow quotidien fait un `git pull
  --rebase` avant de pousser (3 essais). Ne pas retirer cette étape.
- **Retards de GitHub** : les tâches planifiées partent avec plusieurs heures
  de retard (la collecte de 6 h UTC tourne vers 15 h 30).
- **Licence de la police FranceTV Brown** (Lineto) : réservée aux salariés de
  France Télévisions, interdite sur un serveur public. Le dépôt et la page sont
  publics : ne jamais ajouter les fichiers de police au dépôt.
- **Structure des pages AN** : la collecte lit du HTML ; si l'AN change sa mise
  en page, des rubriques se vident. Diagnostiquer avec `debug-scrutin.yml` ou
  `--dump-scrutin` avant de corriger, sans deviner la structure.
- **Accès réseau de l'agent** : dans Claude Code sur le web, utiliser
  l'environnement « veille-deputes-normandie », qui autorise
  `www.assemblee-nationale.fr`, `www.nosdeputes.fr` et
  `data.assemblee-nationale.fr`. Ne jamais contourner une restriction réseau en
  faisant exécuter du code par GitHub Actions.
- Le dépôt est **public** : aucune adresse de destinataire, aucun secret dans
  le code.

## Priorités (détail dans `A-FAIRE.md`)

1. **Passer aux données ouvertes de l'AN** (`data.assemblee-nationale.fr`) pour
   les votes : historique complet depuis juillet 2024, plus rapide et plus
   fiable, condition d'une extension aux autres régions. Commencer par
   télécharger le fichier des scrutins et **vérifier sa structure réelle**
   avant d'écrire le code.
2. Hébergement interne (une note détaillée a été rédigée pour le service
   concerné) : dépôt privé, serveur web avec contrôle d'accès, relais SMTP
   interne.
3. Extension à d'autres régions : regrouper les éléments régionaux (liste des
   députés, carte des circonscriptions, mots-clés, éditions, textes) dans un
   fichier de configuration par région.
4. Passage de relais : procédure simple pour gérer les destinataires de la
   newsletter.
