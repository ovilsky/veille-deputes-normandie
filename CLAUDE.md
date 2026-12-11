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
61, 76 ; 17e législature) à partir du site de l'Assemblée nationale (AN) et,
pour les votes, de ses données ouvertes (`data.assemblee-nationale.fr`).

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
| `fetch_activite_deputes.py` | Collecte quotidienne : votes depuis les données ouvertes de l'AN, pages AN de chaque député (questions, rapports, propositions, vidéos), indice NosDéputés.fr ; écrit `activite-data.json` et réinjecte les données dans `index.html` |
| `activite-data.json` | Toutes les données. Relu à chaque collecte : filet de sécurité si les données ouvertes ou NosDéputés.fr ne répondent pas, ne jamais le perdre |
| `index.html` | La page (HTML/CSS/JS sans framework, Leaflet inliné). Les données y sont injectées entre `// __ACTIVITY_DATA_START__` et `// __ACTIVITY_DATA_END__` ; au chargement, la page tente aussi `fetch('activite-data.json')` |
| `digest_hebdo.py` | Génère les deux éditions du mail (`digest-<édition>.html` + `.sujet.txt`, ignorés par git) |
| `envoi_mail_hebdo.py` | Envoie les deux éditions par SMTP (destinataires en Cci, mode `--test`) |
| `carte-deputes-normandie-embed.html` | Carte + fiches à intégrer sur le site public de la rédaction (sans lien vers l'outil interne) |
| `.github/workflows/update-daily.yml` | Robot quotidien (cron `0 6 * * *`) : collecte puis commit des données sur `main` |
| `.github/workflows/mail-hebdo.yml` | Newsletter (cron `0 12 * * 0`, dimanche) ; lancement manuel en mode test par défaut |
| `.github/workflows/debug-scrutin.yml` | Diagnostic d'un scrutin : `--debug-scrutin <numéro>` (ce que le script retient des données ouvertes) / `--dump-scrutin <url>` (texte brut de la page web) |
| `A-FAIRE.md` | Liste des tâches et priorités : **lis-la au début de chaque session** |
| `requirements.txt` | `requests`, `beautifulsoup4` |

## Données (`activite-data.json`)

Clés : `generated_at`, `votes_politique`, `assiduite_statut`, `sources`,
`note`, `deputes` (indexé par identifiant AN `PAxxxxxx`). Par député : `nom`,
`dept`, `circo`, `groupe`, `questions`, `rapports`, `propositions`, `votes`,
`interventions`, `assiduite`.

- Les dates sont en toutes lettres (« 24 novembre 2026 ») ;
  `parse_date_fr` (Python) et `parseFrenchDate` (JS) les lisent.
- Un vote : `date`, `objet` (« Scrutin public n°… sur … »), `type_vote`
  (`final` ou `amendement normand`), `position` (Pour / Contre / Abstention /
  Non votant / Non enregistré), `resultat`, `url`, `conforme_groupe`,
  `detail_groupe` (décompte du groupe du député), `groupe` (groupe **au moment
  du vote**) ; facultatifs : `par_delegation`, `mise_au_point` (position que le
  député dit avoir voulu exprimer ; ne change pas le vote officiel).
- `votes_politique` : `source`, `historique_depuis` (2024-10-08),
  `dernier_scrutin`, `a_jour` (false = données ouvertes injoignables, bandeau
  dans la page), `date_donnees`.

## Collecte : règles importantes

- **Votes : données ouvertes de l'AN** (depuis décembre 2026). Deux archives
  téléchargées à chaque collecte (quelques secondes) :
  `17/loi/scrutins/Scrutins.json.zip` (un JSON par scrutin, toute la
  législature depuis le n° 1 du 8 octobre 2024, mis à jour chaque nuit) et
  `17/amo/tous_acteurs_mandats_organes_xi_legislature/AMO30_…zip` (noms des
  groupes et appartenance datée de chaque député). Structure vérifiée le
  11/12/2026, documentée en tête de la section « Positions de vote » du script.
  Pièges : un élément seul n'est pas dans une liste (`_liste()`) ; 146
  scrutins ont tous leurs groupes codés `PO0` (groupe retrouvé par les
  mandats) ; **le champ `positionMajoritaire` de l'AN est faux dans ~3 % des
  cas** : la majorité du groupe est recalculée sur le décompte
  (`position_majoritaire()`, égalité = non déterminé) ; « Non votant » =
  président de séance ou membre du gouvernement, pas un absent.
- **Votes conservés (choix de la rédaction)** : votes finaux sur un texte
  (ensemble, parties du budget, article unique d'une proposition de loi ou de
  résolution, proposition de résolution), motions, déclarations du
  gouvernement, **et** amendements ou sous-amendements déposés par un des 28
  députés. Liste blanche (`VOTE_FINAL_RE`) : tout le reste (autres
  amendements, articles, procédure) est écarté par `type_vote()`. Apostrophes
  typographiques et fautes de frappe de l'AN (« amendemement ») tolérées.
  L'auteur d'un amendement est repéré dans l'intitulé par `auteurs_normands()`
  (sans tenir compte des accents ; pour un sous-amendement, seul son auteur
  compte) ; pour les noms partagés (`NOMS_HOMONYMES` : Martin, Brun), le
  prénom est exigé.
- **Historique** : toute la législature est relue à chaque collecte. Les votes
  du run précédent sur un scrutin pas encore publié dans les données ouvertes
  sont gardés. Si l'AN ne répond pas (ou si aucun vote n'est lu), les votes du
  run précédent sont repris tels quels et `votes_politique.a_jour = false`.
- **Groupe d'un député** : relu chaque jour dans les données ouvertes
  (`groupe_actuel()`) ; le groupe écrit dans `DEPUTES` n'est qu'une valeur de
  secours (Philippe Brun est non inscrit depuis le 17/09/2026).
- **Intitulés des textes** : la page AN d'un texte porte son intitulé sur une
  ligne finissant par « , n° <numéro> » (`fetch_document_theme`) ; les
  intitulés déjà trouvés sont repris (`titres_connus()`).
- **NosDéputés.fr** : un seul appel au flux de synthèse, correspondance par
  `id_an` puis slug puis nom. Site lent (jusqu'à 60 s) : 4 essais, puis reprise
  des valeurs précédentes avec `assiduite_statut.a_jour = false` (bandeau dans
  la page). **9 députés n'y figurent pas** (vérifié) : c'est un manque de
  couverture, pas un bug.
- **Politesse envers l'AN** : 1,5 s entre deux requêtes sur les pages web,
  réessais sur 502/503 (`get()`). Ne pas réduire.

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
- **À propos** (`#aboutView`, adresse directe `…/#a-propos`, utilisée dans
  les mails) : fonctionnement, rôle de l'IA (aide au développement seulement,
  aucune IA dans le traitement), limites à connaître avant de publier,
  newsletter, contact, détail des sources. **À garder à jour** quand une règle
  ou une limite change (comme l'encadré des votes).
- Listes par paquets de 20 (`chronoLimite`, `boutonPlus`).
- Encadré des limites des votes (`votesLimiteHtml`) affiché partout où il y a
  des votes : à garder à jour si la règle change.
- **Charte ici Normandie** : bleu `#0063F3`, bleu foncé `#001ED3`, noir ;
  couleurs en variables CSS sur `:root`. Pas de logo pour l'instant (choix de la
  rédaction). Titres en FranceTV Brown **seulement si la police est installée
  sur le poste** (`@font-face` en `local()`), texte en Figtree.
- Bandeau rouge « outil en cours de développement » en haut de page : à
  garder tant que l'outil est un prototype.
- Balise `<meta name="robots" content="noindex, nofollow">` : la page ne doit
  pas être indexée par les moteurs de recherche. Ce n'est pas un contrôle
  d'accès : toute personne qui a l'adresse peut ouvrir la page.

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

- **Votes** : l'historique se reconstruit à partir des données ouvertes, mais
  `activite-data.json` reste le filet de sécurité en cas de panne : ne jamais
  repartir d'un fichier vide.
- **Fusion pendant un run** : le workflow quotidien fait un `git pull
  --rebase` avant de pousser (3 essais). Ne pas retirer cette étape.
- **Retards de GitHub** : les tâches planifiées partent avec plusieurs heures
  de retard (la collecte de 6 h UTC tourne vers 15 h 30).
- **Licence de la police FranceTV Brown** (Lineto) : réservée aux salariés de
  France Télévisions, interdite sur un serveur public. Le dépôt et la page sont
  publics : ne jamais ajouter les fichiers de police au dépôt.
- **Structure des pages AN** : la collecte lit du HTML (questions, textes,
  vidéos) ; si l'AN change sa mise en page, des rubriques se vident. Pour les
  votes, si la structure des fichiers ouverts change, la collecte garde les
  votes précédents et affiche le bandeau. Diagnostiquer (`debug-scrutin.yml`,
  `--debug-scrutin`, `--dump-scrutin`) avant de corriger, sans deviner la
  structure.
- **Accès réseau de l'agent** : dans Claude Code sur le web, utiliser
  l'environnement « veille-deputes-normandie », qui autorise
  `www.assemblee-nationale.fr`, `www.nosdeputes.fr` et
  `data.assemblee-nationale.fr`. Ne jamais contourner une restriction réseau en
  faisant exécuter du code par GitHub Actions.
- Le dépôt est **public** : aucune adresse de destinataire, aucun secret dans
  le code.

## Priorités (détail dans `A-FAIRE.md`)

1. Hébergement interne (une note détaillée a été rédigée pour le service
   concerné) : dépôt privé, serveur web avec contrôle d'accès, relais SMTP
   interne.
2. Extension à d'autres régions : regrouper les éléments régionaux (liste des
   députés, carte des circonscriptions, mots-clés, éditions, textes) dans un
   fichier de configuration par région. Les votes sont prêts : les données
   ouvertes couvrent tous les députés.
3. Passage de relais : procédure simple pour gérer les destinataires de la
   newsletter.
