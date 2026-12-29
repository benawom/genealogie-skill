# Genealogy research

[Version française](../SKILL.md)

Respond in the user's language. Start with a documented fact and work back one generation at a time. For each proposed relationship, explain what the source says, what you infer and which record could resolve the question.

## Establish the starting point

- Read the project instructions, recent research log and collected sources. Identify the starting person, location, period, last established relationship and open question. If several people match, ask for a distinguishing detail.
- Follow the requested scope. For a progress report, read and summarize. For research, compare sources and propose checks. For an update, edit the designated files. If someone else is examining registers, give them targeted records and references so they can pursue the leads.
- Use the source of record designated by the user. When a shared folder is authoritative, reread the latest versions before making changes. Local copies and ZIP archives may be older.

## Search and compare

1. Record name variants, everyday given names, spouses, occupations, hamlets, dates and witnesses. Search by couple, child and neighboring town. Preserve the original spelling alongside the search form.
2. Prefer accessible text from profiles, catalogs, indexes and transcriptions. Where possible, check decisive passages against the image or supplied copy of a record. Limit OCR to the relevant passages. Place uncertain readings in brackets and give plausible alternatives.
3. Depending on the period and location, consult archive catalogs, genealogy society indexes, libraries and accessible trees on Geneanet, Heredis Online, FamilySearch, MyHeritage or other platforms. Check coverage for the specific town and year. A provincial collection may omit a town.
4. Trace citations. Record the tree author, profile, cited document, archival reference and image number when available. Follow the reference to the document if accessible. Trees copied from the same author provide a single lead. Treat hidden or inaccessible results as unknown.
5. If a register is missing, look for another document likely to name the person. A child's marriage record may identify parents. A marriage contract, estate division or probate file may name heirs. A census may show siblings together. For migration, compare records in both countries, naturalization files, population registers and conscription lists. Check local availability.
6. To distinguish people with the same name, build a timeline for each household. Compare spouses, signatures, witnesses, residences and ages. Look for a burial between two baptisms with the same given name. Test each hypothesis against facts that could disprove it. Preserve conflicting readings and specify the next check.

## Assess each claim

Use the project's evidence levels. If it has none, use these.

| Level | Criterion |
|---|---|
| Established | An identifiable, legible document states the fact or relationship, and the person's identity is sufficiently clear. |
| Probable | Independent clues converge, but a detail needed to identify the person or confirm the relationship is missing. |
| To verify | A tree, index, testimony, unexamined citation, name match or unresolved hypothesis. |
| Ruled out | Documented evidence contradicts the hypothesis. Preserve the reason and reference. |

Assess facts individually. A record can establish a marriage without naming parents. A grandparent's identity may leave the family branch uncertain. Even a precise date in a tree is a lead. Distinguish birth from baptism, death from burial and the event date from the registration date. Preserve the original date before conversion.

## Keep a usable record

For each source, record the repository or author, document type, town, date, record number, call number, page or image, stable link and access date when available. Distinguish the profile you read, the source it cites and the document you actually examined. For a negative search, specify the years, parishes, pages or filters checked and known gaps.

Reuse the project's existing identifiers, columns and conventions. For a new project, propose three simple tables or equivalent sections in a document.

| Table | Useful fields |
|---|---|
| Sources | ID, citation, location, access status, fact recorded |
| Leads | ID, question, person or couple, hypothesis, evidence level, sources, conflicting clue, next check |
| Log | Date, location or site, search and scope, result, references, next action |

When editing, add hypotheses to the leads and link sources by ID. Preserve earlier data. For CSV files, keep the encoding, delimiter, quoting and line endings. For GEDCOM files, retain IDs, relationships, citations and existing extensions. Verify the result before replacing a file.

When people or agents work concurrently, compare the starting version with the current one before writing. Merge compatible additions, check IDs and references, then reread the saved version. Keep conflicting proposals separate and report the conflict. If direct editing is unavailable, supply the rows to add with their references.

## Choose what to verify next

For GEDCOM or CSV data, run `python3 scripts/arbres.py SOURCE --racine ID --priorites` from the skill folder. It ranks unverified links by the number of distinct people reachable through each link, including the parent. Review competing parentage claims separately. Consider record availability and proximity to the starting person. The count measures the scope of the uncertainty, not the strength of the evidence.

## Check deaths reported before a record

When a record says a parent was already deceased, compare the record date with each proposed death date for that parent. Include both spouses when looking up marriage records. Compare only the date components shared by both entries. A matching year alone cannot establish the sequence. A date marked “before” gives an upper bound rather than a death date.

For the documented CSV tables, run `python3 scripts/verifier.py DIRECTORY` from the skill folder. The [checker](../scripts/verifier.py) matches a French note such as “Mort avant février 1828 (S1)” to an established parent-child link and a single established record from the same source and year. Review incomplete or ambiguous evidence manually. For GEDCOM or other formats, apply the same reasoning to the available records.

Report both citations, dates and evidence levels. Check the transcription, spouse, residence and informants to distinguish people with the same name. Keep competing hypotheses open until resolved. Zero conflicts with zero comparisons confirms no dates.

The checker also flags established links without a recognized source and births after a mother's recorded death when the dates are comparable. It checks full local paths under `actes/` or `documents/` in the `adresse` column of `sources.csv`. Review warnings before changing the data.

## Generate both ancestry views

Use the project's existing chart generator if it meets the request. Otherwise, use [scripts/arbres.py](../scripts/arbres.py) with Python 3.9 or later. The input is a folder containing `personnes.csv`, `liens.csv` and optionally `evenements.csv`, or a UTF-8 GEDCOM file. For other formats, prepare a working copy using original IDs and explicit parent-child links.

1. Identify the starting person. If needed, run `python3 scripts/arbres.py SOURCE --liste` from the skill folder. Replace SOURCE with the local path. For people with the same name, use the confirmed ID.
2. Choose a separate output folder per person and run `python3 scripts/arbres.py SOURCE --racine ID --sortie DIRECTORY`. Add `--png` to generate both images if Playwright and Chromium are installed. Otherwise, use **Exporter en PNG** on each HTML page. Use **Tout déplier** to expand all branches before exporting the full tree.
3. Check the starting person, parents and generation count. The self-contained `arbre.html` and `roue.html` pages show direct ancestors. The wheel is limited to ten generations. PNG exports show the chart without interactive profiles. If relationships are ambiguous or cyclic, flag the problem and ask which lineage to show.
4. Keep output local unless sharing is requested. Both views include names. For living people or people of unknown status, show only the year and omit locations and occupations. Keep family files out of the public skill repository.

The ↺ symbol marks a person who appears on multiple branches under the same ID. To prepare a copy for sharing, add `--public` and use a separate output directory. The generator hides names, dates, places and occupations for living people and people of unknown status, and replaces IDs in the pages. Review the result before sharing because family relationships remain visible.

## Respect access limits and privacy

Limit research to relevant people and data. Minimize details about living people and seek permission before sending their data to external services. Respect access controls, consultation limits and reproduction rights. If blocked, record the limitation and continue with authorized sources. Obtain permission before contacting someone, paying, submitting a tree or publishing family data.

## Report findings

Lead with the answer. Link to sources and edited files. For each important lead, explain the uncertainty and name the next check, including location and period. If several records are promising, prioritize the one that could resolve the most competing hypotheses.

**Fictional example.** One tree gives a death in 1892 and cites a specific image. Another gives 1894 while citing the first tree. The 1892 register has yet to be read. Mark both dates for verification, record the dependency between the trees and check the cited image first. Verify the spouse and residence before linking the record.
