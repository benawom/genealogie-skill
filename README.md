# Généalogie avec un assistant IA

**Français** · [English](README.en.md)

[Instructions du skill en français](genealogie/SKILL.md) · [Instructions en anglais](genealogie/references/en.md)

Un skill en français pour enquêter sur une branche familiale, retrouver les sources d’un arbre en ligne, tenir un journal de recherche et dessiner son ascendance. Il suit le format [Agent Skills](https://agentskills.io/specification). La recherche fonctionne sans clé API ni service de généalogie imposé. Le générateur de dessins fonctionne localement.

## Installation

Téléchargez le dépôt avec **Code → Download ZIP**, puis décompressez-le. Copiez le dossier `genealogie` dans le répertoire adapté à votre assistant. Le fichier `SKILL.md` doit se trouver directement dans ce dossier.

| Assistant | Pour tous vos projets | Pour un seul projet |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/genealogie/` | `.claude/skills/genealogie/` |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/genealogie/` | `.agents/skills/genealogie/` |

Dans un autre assistant compatible Agent Skills, importez le dossier `genealogie` selon sa documentation. Si l’assistant accepte uniquement des instructions en texte, joignez [SKILL.md](genealogie/SKILL.md) et demandez-lui de suivre son contenu.

## Première enquête

Ouvrez une conversation dans votre dossier de recherches. Dans Claude Code, utilisez `/genealogie`. Dans Codex, mentionnez `$genealogie`. Pour commencer, un acte ou une transcription suffit.

> À partir de cet acte de mariage, identifie les parents qui sont explicitement nommés. Relève les incertitudes et propose les deux documents à chercher en priorité. Donne les références et garde les hypothèses à vérifier.

Pour croiser des arbres, donnez les liens des fiches et le dernier fait établi. Pour continuer une enquête à plusieurs, indiquez le dossier partagé qui fait référence et les fichiers que l’assistant peut mettre à jour.

> Lis le journal et les tableaux récents du dossier partagé. Compare les arbres que je t’ai indiqués aux actes déjà lus. Ajoute les pistes et leurs sources au journal, puis vérifie la version enregistrée. Garde les filiations incertaines à confirmer.

L’accès aux sites et aux dossiers dépend des outils disponibles dans votre assistant. Vous pouvez aussi fournir des extraits ou des copies d’actes. Gardez vos données familiales dans un dossier privé distinct de ce dépôt public.

## Choisir le prochain acte à chercher

```sh
python3 genealogie/scripts/arbres.py ~/Famille/arbre.ged --racine I1 --priorites
```

Le rapport classe les liens à vérifier selon le nombre de personnes qui en dépendent dans l’ascendance, parent inclus. Une personne présente sur plusieurs branches ne compte qu’une fois par lien. Les hypothèses concurrentes restent séparées. Le classement fonctionne aussi sur un dossier de CSV. Dans un GEDCOM sans niveaux de preuve, tous les liens sont à examiner. Ce nombre mesure l’enjeu d’une vérification, pas la probabilité d’une filiation.

## Vérifier les dates et les sources

Le [vérificateur](genealogie/scripts/verifier.py) lit les tableaux sans les modifier. Depuis la racine du dépôt téléchargé, avec Python 3.9 ou plus récent, indiquez le dossier des CSV.

```sh
python3 genealogie/scripts/verifier.py ~/Famille/tables
```

En plus des colonnes décrites ci-dessous, ajoutez `note` dans `personnes.csv`, `source` et `niveau` dans `liens.csv` et `evenements.csv`, et un fichier `sources.csv` avec la colonne `id`. Pour un mariage, indiquez le second époux dans `avec`. Utilisez les dates `AAAA`, `AAAA-MM` ou `AAAA-MM-JJ`.

Exemple fictif. La note « Mort avant février 1828 (S1) » correspond à un mariage du 3 février 1828. Si le lien parent-enfant et cet acte sont marqués `prouvé` avec la référence `S1`, un décès proposé en 1832 déclenche un signalement. Une date limitée à 1828 reste compatible. Le script ignore les bornes `avant` et les références qui ne permettent pas d’identifier un acte unique. Il affiche le nombre de comparaisons et les conflits à examiner. Zéro comparaison signifie qu’aucun rapprochement n’a été possible.

Le script signale aussi les liens `prouvé` qui citent une source inconnue ou vide et les naissances postérieures au décès de la mère lorsque les dates sont comparables et sans qualificatif. Pour ce dernier contrôle, renseignez `sexe` avec `F` pour la mère. Les alertes invitent à relire les actes.

Si `sources.csv` contient une colonne `adresse`, le script vérifie les chemins complets qui commencent par `actes/` ou `documents/`, à partir du dossier parent des tableaux. Par exemple, `actes/mariage.jpg` désigne `~/Famille/actes/mariage.jpg` pour les tableaux de `~/Famille/tables`. Pour plusieurs chemins, donnez chaque chemin complet et séparez-les par « et ». Les URL ne sont pas consultées.

## Dessiner son ascendance

> Génère l’arbre à branches et la roue d’ascendance de la personne I1 à partir de mon GEDCOM. Enregistre les deux vues en HTML et en PNG dans un nouveau dossier privé.

Le [générateur](genealogie/scripts/arbres.py) fonctionne aussi depuis un terminal avec Python 3.9 ou plus récent. Depuis la racine du dépôt téléchargé, utilisez le chemin de votre fichier GEDCOM UTF-8 ou de votre dossier de tableaux. Remplacez `I1` par l’identifiant voulu. Le dossier de sortie doit rester hors du dépôt public.

```sh
python3 genealogie/scripts/arbres.py ~/Famille/arbre.ged --liste
python3 genealogie/scripts/arbres.py ~/Famille/arbre.ged --racine I1 --sortie ~/Famille/ascendance-I1
```

| Fichier | Fonctions |
|---|---|
| `arbre.html` | Déplier les branches, chercher par nom, ouvrir une fiche ou se concentrer sur un ancêtre. |
| `roue.html` | Voir les générations en cercles, agrandir le dessin et survoler une case. La roue affiche jusqu’à dix générations. |

Les pages s’ouvrent hors ligne. **Exporter en PNG** enregistre le dessin visible, sans les fiches ni les commandes. Dans l’arbre, cliquez d’abord sur **Tout déplier** pour inclure toutes les branches. Pour produire directement `arbre.png` et `roue.png`, ajoutez `--png` à la commande de génération après avoir installé Playwright et Chromium dans le même environnement Python.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
```

Le symbole ↺ indique un ancêtre présent sur plusieurs branches sous le même identifiant. Pour préparer une copie à partager, ajoutez `--public` et choisissez un dossier de sortie distinct. Cette option remplace les identifiants dans les pages et masque les noms, dates, lieux et professions des personnes vivantes ou de statut inconnu. Les liens familiaux et les personnes décédées restent visibles. Relisez les fichiers avant de les partager.

Les tableaux CSV utilisent UTF-8 et le séparateur point-virgule. Les colonnes supplémentaires sont acceptées.

| Fichier | Colonnes requises | Colonnes facultatives |
|---|---|---|
| `personnes.csv` | `id`, `prenoms`, `nom_naissance` | `sexe` (M ou F), `vivant` (non pour un décès connu), `metier` |
| `liens.csv` | `personne_a` (parent), `type` (parent de), `personne_b` (enfant) | `niveau` (prouvé, probable, possible ou écarté) |
| `evenements.csv` (facultatif) | `personne`, `type` (naissance ou décès), `date` | `lieu`, `niveau`, `precision` |

Les vues représentent les ascendants directs d’une personne. Les liens écartés sont exclus. Un GEDCOM fournit les individus et les familles, sans niveau de preuve déduit. Si plusieurs filiations se concurrencent, préparez une copie avec les liens à représenter. Les fichiers contiennent des noms, même lorsque les dates des personnes vivantes sont réduites à l’année.

## Sources d’inspiration

Ces fonctionnalités ont été écrites pour ce skill à partir des idées suivantes.

- Prioriser les liens selon le nombre d’ancêtres concernés. [Matt Prusak, autoresearch-genealogy](https://github.com/mattprusak/autoresearch-genealogy/blob/main/README.md)
- Vérifier la chronologie mère-enfant, les sources des liens prouvés et le masquage des vivants. [Romain Sanges, genealogie](https://github.com/RSanges/genealogie/blob/main/scripts/arbre.py)
- Repérer les pièces locales citées mais absentes. [Romain Delfosse, sosa-nostra](https://github.com/rdelfosse/sosa-nostra/blob/main/verifier-arbre.py)
- Repérer les ancêtres communs à plusieurs branches dans les dessins. [Victor Kuznetsov, genealogy-research-skill](https://github.com/wiltodelta/genealogy-research-skill/blob/main/README.md)
