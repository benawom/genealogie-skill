---
name: genealogie
description: Enquête généalogique sur une personne, un couple ou une branche. Utiliser pour remonter une filiation, croiser des arbres en ligne, lire des actes et des registres, distinguer des homonymes, rechercher des sources, mettre à jour un GEDCOM ou un journal de recherche, ou générer un arbre à branches et une roue d’ascendance en HTML et PNG. For family history research, evidence tracking and ancestry charts.
---

# Enquête généalogique

For the English version of these instructions, see [Genealogy research](references/en.md).

Répondre dans la langue de la personne. Partir d’un fait documenté et traiter une génération à la fois. Pour chaque lien proposé, indiquer ce que la source dit, ce qu’on en déduit et quel document permettrait de trancher.

## Définir le point de départ

- Lire les consignes du projet, le journal récent et les sources déjà réunies. Identifier la personne de départ, le lieu, la période, le dernier lien établi et la question ouverte. Si plusieurs personnes correspondent, demander le repère qui les distingue.
- Respecter le périmètre demandé. Pour un bilan, lire et résumer. Pour une recherche, comparer les sources et proposer des vérifications. Pour une mise à jour, intervenir dans les fichiers désignés. Si un autre chercheur examine les registres, lui fournir les actes à cibler et les références sans refaire son travail.
- Utiliser la source de travail que la personne a désignée. Si un dossier partagé fait référence, relire ses versions récentes avant toute modification. Une copie locale ou une archive ZIP peut être plus ancienne.

## Chercher et comparer

1. Relever les variantes du nom, les prénoms d’usage, le conjoint, le métier, les lieux-dits, les dates et les témoins. Chercher aussi par couple, par enfant et par commune voisine. Garder la graphie originale à côté de la forme utilisée pour la recherche.
2. Privilégier le texte accessible des fiches, inventaires, index et transcriptions. Pour un acte, vérifier les passages décisifs dans l’image ou la copie fournie lorsque c’est possible. Limiter l’OCR aux passages utiles. Une lecture incertaine reste entre crochets, avec les variantes plausibles.
3. Selon le lieu et l’époque, consulter les catalogues d’archives, les relevés associatifs, les bibliothèques et les arbres accessibles sur Geneanet, Heredis Online, FamilySearch, MyHeritage ou d’autres plateformes. Vérifier la couverture de la commune et de l’année. Une collection couvrant une province entière peut omettre une commune.
4. Remonter les citations. Relever l’auteur de l’arbre, la fiche, le document cité, la cote et la vue si elles sont données. Suivre la référence jusqu’au document quand il est accessible. Deux arbres qui reprennent le même auteur comptent comme une seule piste. Un résultat masqué ou inaccessible reste inconnu.
5. Si un registre manque, chercher un document qui aurait eu besoin de nommer la personne. Un mariage d’enfant peut identifier ses parents. Un contrat, un partage ou une succession peut nommer des héritiers. Un recensement peut réunir une fratrie. Pour une migration, comparer les actes des deux pays, les dossiers de naturalisation, les registres de population et les listes de recrutement. Vérifier leur disponibilité locale.
6. Pour départager des homonymes, dresser une chronologie par foyer. Comparer les conjoints, les signatures, les témoins, les domiciles et les âges. Chercher une sépulture entre deux baptêmes portant le même prénom. Tester chaque hypothèse contre les faits qui pourraient l’infirmer. En cas de conflit, conserver les deux lectures et préciser la prochaine vérification.

## Évaluer chaque affirmation

Employer les niveaux du projet. À défaut, utiliser les suivants.

| Niveau | Critère |
|---|---|
| Établi | Un document lisible et identifié énonce le fait ou le lien, et l’identité de la personne est suffisamment établie. |
| Probable | Plusieurs indices indépendants convergent, mais il manque un élément pour identifier la personne ou confirmer le lien. |
| À vérifier | Arbre, index, témoignage, référence non consultée, rapprochement par nom ou hypothèse encore ambiguë. |
| Écarté | Un élément documenté contredit l’hypothèse. Conserver la raison et la référence. |

Évaluer les faits séparément. Un acte peut établir un mariage sans donner les parents. Une personne désignée comme grand-parent ne précise pas forcément la branche. Une date exacte dans un arbre reste une piste. Distinguer naissance et baptême, décès et sépulture, date de l’événement et date de déclaration. Garder toute date originale avant conversion.

## Conserver une trace exploitable

Pour chaque source, noter le dépôt ou l’auteur, le type de document, la commune, la date, le numéro d’acte, la cote, la page ou vue, le lien stable et la date de consultation, selon disponibilité. Distinguer la fiche lue, la référence qu’elle cite et le document effectivement lu. Pour un résultat négatif, préciser les années, paroisses, pages ou filtres contrôlés et les lacunes connues.

Si le projet possède déjà un schéma, réutiliser ses identifiants, colonnes et conventions. Pour un nouveau projet, proposer ces trois tableaux simples ou les mêmes rubriques dans un document.

| Tableau | Champs utiles |
|---|---|
| Sources | Identifiant, référence, adresse, état de consultation, fait relevé |
| Pistes | Identifiant, question, personne ou couple, hypothèse, niveau, sources, indice contraire, vérification à faire |
| Journal | Date, lieu ou site, recherche et périmètre, résultat, références, prochaine action |

En cas d’écriture, ajouter les hypothèses aux pistes et relier les sources par leurs identifiants. Préserver les données antérieures. Pour les CSV, conserver l’encodage, le séparateur, les guillemets et les fins de ligne. Pour un GEDCOM, conserver les identifiants, les liens, les citations et les extensions existantes. Vérifier le résultat avant de remplacer un fichier.

Si plusieurs personnes ou agents travaillent en parallèle, comparer la version de départ à la version actuelle avant d’écrire. Fusionner les ajouts compatibles, vérifier les identifiants et les références, puis relire la version enregistrée. Si deux modifications se contredisent, garder les propositions distinctes et signaler le conflit. Quand l’écriture directe est indisponible, fournir les lignes à intégrer avec les références.

## Choisir les prochaines vérifications

Pour un GEDCOM ou des tableaux CSV, exécuter `python3 scripts/arbres.py SOURCE --racine ID --priorites` depuis le dossier du skill. Le classement compte les personnes distinctes accessibles par chaque lien non établi, parent inclus. En cas de filiations concurrentes, examiner les hypothèses séparément. Évaluer aussi la disponibilité des actes et la proximité de la personne de départ. Le nombre de personnes concernées mesure l’enjeu, pas la fiabilité du lien.

## Vérifier les décès antérieurs à un acte

Quand un acte indique qu’un parent est déjà décédé, comparer sa date à chaque décès proposé pour ce parent. Inclure les deux époux dans la recherche des actes de mariage. Comparer seulement la précision commune. Une année identique ne suffit pas à établir l’ordre des événements. Une date marquée « avant » est une borne, pas une date de décès.

Pour les tableaux CSV documentés, lancer `python3 scripts/verifier.py DOSSIER` depuis le dossier du skill. Le [contrôle](scripts/verifier.py) rapproche une note telle que « Mort avant février 1828 (S1) » du lien de parenté prouvé et de l’unique acte prouvé de la même source et année. Si les données sont incomplètes ou ambiguës, examiner les actes manuellement. Pour un GEDCOM ou un autre format, appliquer le même raisonnement aux documents disponibles.

Signaler les deux références, les dates et le degré de certitude. Vérifier la transcription, le conjoint, le domicile et les déclarants pour départager les homonymes. Conserver les hypothèses dans les pistes jusqu’à résolution. Une absence de conflit avec zéro comparaison ne valide aucune date.

Le vérificateur signale aussi les liens prouvés sans source reconnue et les naissances postérieures au décès enregistré de la mère quand les dates sont comparables. Il contrôle les chemins complets de pièces sous `actes/` ou `documents/` dans la colonne `adresse` de `sources.csv`. Vérifier ces alertes avant de corriger les données.

## Générer les deux vues d’ascendance

Quand la personne demande un dessin, utiliser le générateur existant du projet s’il répond à la demande. Sinon, utiliser [scripts/arbres.py](scripts/arbres.py) avec Python 3.9 ou plus récent. La source est un dossier contenant `personnes.csv`, `liens.csv` et éventuellement `evenements.csv`, ou un GEDCOM UTF-8. Pour un autre format, préparer une copie de travail avec les identifiants d’origine et les liens parent-enfant explicitement indiqués.

1. Identifier la personne de départ. Si besoin, exécuter `python3 scripts/arbres.py SOURCE --liste` depuis le dossier du skill. Remplacer SOURCE par le chemin local. En cas d’homonymie, utiliser l’identifiant confirmé.
2. Choisir un dossier de sortie distinct pour chaque personne et exécuter `python3 scripts/arbres.py SOURCE --racine ID --sortie DOSSIER`. Ajouter `--png` pour produire aussi les images si Playwright et Chromium sont installés. Sinon, les pages HTML permettent l’export local par le bouton « Exporter en PNG ». Pour une vue complète, déplier toutes les branches avant l’export.
3. Vérifier la racine, les parents et le nombre de générations. Les pages autonomes `arbre.html` et `roue.html` affichent les ascendants directs. La roue est limitée à dix générations. Les PNG montrent le dessin, sans les fiches interactives. Si un lien est ambigu ou cyclique, signaler le problème et demander quelle filiation représenter.
4. Conserver les sorties localement sauf demande de partage. Les noms figurent dans les deux vues. Pour une personne vivante ou de statut inconnu, limiter les dates à l’année et omettre les lieux et métiers. Ne pas publier les fichiers familiaux avec le skill.

Le symbole ↺ indique une même personne présente sur plusieurs branches sous le même identifiant. Pour préparer une copie à partager, ajouter `--public` et choisir un dossier distinct. Le générateur masque les noms, dates, lieux et métiers des personnes vivantes ou de statut inconnu et remplace les identifiants dans les pages. Relire le résultat avant tout partage, car les liens familiaux restent visibles.

## Respecter les accès et la vie privée

Limiter les recherches aux personnes et données utiles. Pour les personnes vivantes, minimiser les détails et éviter de les transmettre à un service externe sans accord. Respecter les accès, les restrictions de consultation et les droits de reproduction. En cas de blocage, noter la limite et poursuivre sur les sources autorisées. Demander l’accord avant de contacter un tiers, de payer, d’envoyer un arbre ou de publier des données familiales.

## Rendre le résultat

Commencer par la réponse à la question. Donner les liens vers les sources et les fichiers modifiés. Pour chaque piste importante, préciser la raison de l’incertitude et le prochain contrôle, avec un lieu et une période. Si plusieurs actes sont possibles, prioriser celui qui permet de départager le plus d’hypothèses.

**Exemple fictif.** Un arbre donne un décès en 1892 et cite une vue précise. Un autre donne 1894 en citant le premier. Le registre de 1892 n’a pas encore été lu. Inscrire les deux dates à vérifier, noter la dépendance entre les arbres et chercher d’abord la vue citée. Contrôler le conjoint et le domicile avant de rattacher l’acte.
