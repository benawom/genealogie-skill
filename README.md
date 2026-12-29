# Généalogie avec un assistant IA

Un skill en français pour enquêter sur une branche familiale, retrouver les sources d’un arbre en ligne et tenir un journal de recherche. Il suit le format [Agent Skills](https://agentskills.io/specification). Il fonctionne sans script, clé API ni service de généalogie imposé.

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
