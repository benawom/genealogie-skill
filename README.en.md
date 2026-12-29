# Genealogy with an AI assistant

[Français](README.md) · **English**

[Skill instructions in English](genealogie/references/en.md) · [Instructions en français](genealogie/SKILL.md)

Use this skill to research a family branch, trace the sources behind online family trees, keep a research log and draw ancestry charts. It follows the [Agent Skills specification](https://agentskills.io/specification). Research requires no API key or specific genealogy service. The chart generator runs locally.

## Installation

On GitHub, select **Code → Download ZIP** and extract the archive. Copy the entire `genealogie` folder to the appropriate location for your assistant. Keep `SKILL.md` directly inside that folder.

| Assistant | All projects | One project |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/genealogie/` | `.claude/skills/genealogie/` |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/genealogie/` | `.agents/skills/genealogie/` |

For another assistant that supports Agent Skills, follow its instructions for importing the `genealogie` folder. If it only accepts plain text, attach the [English instructions](genealogie/references/en.md) and ask it to follow them.

## Your first investigation

Start a conversation in your research folder. Use `/genealogie` in Claude Code or mention `$genealogie` in Codex. A single record or transcription is enough to get started.

> Read this marriage record and identify the parents it explicitly names. Flag uncertain readings and suggest the two records I should look for next. Cite your sources and mark any hypotheses that need verification.

To compare family trees, provide links to the profiles and the last fact you have verified. If you are working with others, identify the shared folder that holds the current records and specify which files the assistant may edit.

> Read the latest research log and tables in the shared folder. Compare the family trees I linked to the records we have already read. Add the leads and their sources to the log, then check the saved version. Keep uncertain parent-child relationships open for verification.

Access to websites and folders depends on the tools available to your assistant. You can also supply extracts or copies of records. Keep family data in a private folder outside this public repository.

## Choosing the next record to find

```sh
python3 genealogie/scripts/arbres.py ~/Family/tree.ged --racine I1 --priorites
```

The report ranks unverified links by the number of people who depend on them in the ancestry, including the parent. Each person counts once per link, even when they appear on several branches. Competing claims remain separate. The report also works with a CSV folder. In a GEDCOM without evidence levels, every link needs review. The count measures the impact of a check, not the likelihood of a relationship.

## Checking dates and sources

The [checker](genealogie/scripts/verifier.py) reads CSV tables without changing them. From the downloaded repository's root, use Python 3.9 or later and pass the CSV folder.

```sh
python3 genealogie/scripts/verifier.py ~/Family/tables
```

In addition to the columns listed below, include `note` in `personnes.csv`, `source` and `niveau` in both `liens.csv` and `evenements.csv`, and a `sources.csv` file with an `id` column. For a marriage, put the second spouse's ID in `avec`. Use dates in `YYYY`, `YYYY-MM` or `YYYY-MM-DD` format.

Fictional example. The French note “Mort avant février 1828 (S1)” means “Died before February 1828 (S1).” If the parent-child link and a marriage record dated February 3, 1828 are both marked `prouvé` and cite `S1`, a proposed death in 1832 triggers a warning. A date given only as 1828 is still compatible. The checker skips upper bounds marked `avant` and citations that do not identify a unique record. It reports the number of comparisons and conflicts in French. Zero comparisons means no matching evidence was found.

The script also flags links marked `prouvé` with an unknown or empty source and births after a mother's recorded death when the dates are comparable and unqualified. For the latter check, set the mother's `sexe` to `F`. Review the records before making corrections.

If `sources.csv` has an `adresse` column, the script checks complete paths starting with `actes/` or `documents/` relative to the parent directory of the CSV folder. For example, `actes/marriage.jpg` points to `~/Family/actes/marriage.jpg` for tables in `~/Family/tables`. To list several files, provide each complete path and separate them with “et”. The script does not open URLs.

## Drawing ancestry charts

> Generate a branching family tree and an ancestry wheel for person I1 from my GEDCOM file. Save both views as HTML and PNG in a new private folder.

You can run the [chart generator](genealogie/scripts/arbres.py) from a terminal with Python 3.9 or later. From the root of the downloaded repository, pass the path to your UTF-8 GEDCOM file or CSV folder. Replace `I1` with the person's ID. Choose an output folder outside the public repository.

```sh
python3 genealogie/scripts/arbres.py ~/Family/tree.ged --liste
python3 genealogie/scripts/arbres.py ~/Family/tree.ged --racine I1 --sortie ~/Family/ancestry-I1
```

The first command lists people and their IDs. The second uses `--racine` to select the starting person and `--sortie` to set the output folder. The command options, filenames and chart controls use French labels.

| File | Features |
|---|---|
| `arbre.html` | Expand branches, search by name, open a profile or focus on an ancestor. |
| `roue.html` | View generations in concentric rings, enlarge the chart and hover over a segment. The wheel shows up to ten generations. |

Both pages work offline. Select **Exporter en PNG** (Export as PNG) to save the visible chart without profiles or controls. In the tree, select **Tout déplier** (Expand all) first to include every branch. To generate `arbre.png` and `roue.png` directly, add `--png` to the second command after installing Playwright and Chromium in the same Python environment.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
```

The ↺ symbol marks an ancestor who appears on multiple branches under the same ID. To prepare a copy for sharing, add `--public` and choose a separate output folder. This option replaces IDs in the pages and hides names, dates, places and occupations for living people and people of unknown status. Family relationships and deceased people remain visible. Review the output before sharing it.

## CSV input

Use UTF-8, a semicolon delimiter and the exact filenames and column names below. Extra columns are accepted.

| File | Required columns | Optional columns |
|---|---|---|
| `personnes.csv` | `id`, `prenoms` (given names), `nom_naissance` (birth surname) | `sexe` (M or F), `vivant` (`non` for a known death), `metier` (occupation) |
| `liens.csv` | `personne_a` (parent ID), `type` (literal `parent de`), `personne_b` (child ID) | `niveau` (`prouvé` for established, `probable` for probable, `possible` for unverified or `écarté` for ruled out) |
| `evenements.csv` (optional) | `personne` (person ID), `type` (`naissance` for birth or `décès` for death), `date` | `lieu` (place), `niveau` (evidence level), `precision` (date qualifier) |

The charts show one person's direct ancestors. They exclude relationships marked `écarté`. GEDCOM imports use individual and family records without assigning an evidence level. If competing parentage claims exist, prepare a working copy containing the relationships you want to display. The output includes names even when dates for living people are limited to the year.

## Sources of inspiration

These features were written for this skill and inspired by the following projects.

- Ranking links by the number of affected ancestors. [Matt Prusak, autoresearch-genealogy](https://github.com/mattprusak/autoresearch-genealogy/blob/main/README.md)
- Checking mother-child chronology and citations for established links, and masking living people. [Romain Sanges, genealogie](https://github.com/RSanges/genealogie/blob/main/scripts/arbre.py)
- Finding missing local documents cited in the records. [Romain Delfosse, sosa-nostra](https://github.com/rdelfosse/sosa-nostra/blob/main/verifier-arbre.py)
- Marking shared ancestors across chart branches. [Victor Kuznetsov, genealogy-research-skill](https://github.com/wiltodelta/genealogy-research-skill/blob/main/README.md)
