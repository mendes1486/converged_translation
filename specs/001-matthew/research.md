# Research and decisions

Translation method: see `reports/Koine Greek translation of Matthew.md` and the
`koine-translation` skill. The decisions below cover the pipeline.

## How to run seven agents

- **Decision**: a Python runner starts a headless `claude -p` process for each agent turn, with its
  working directory in a per-agent folder outside the repository,
  `--tools "Read,Write,Edit,Grep,Glob"`, `--permission-mode acceptEdits`, `--strict-mcp-config`,
  `--disable-slash-commands` and a restricted `--setting-sources`.
- **Rationale**: no shell or web tool exists for the agent, and reads outside the working directory
  are not granted. Each turn starts with a fresh context.
- **Alternatives**: in-session subagents (share the filesystem, so independence rests on
  instructions); calling the API directly (more code and a separate key).
- **Verified** (CLI 2.1.353, `python -m pipeline probe`, all checks pass): `--restricted` refuses
  reads, searches and writes outside the folder; no web tool; no project instructions reach the
  agent. The runner adds `--restricted --safe-mode --permission-prompts none` and its own system
  prompt. The CLI still attaches the signed-in account's email address to each run.

## Model

- **Decision**: every role uses `claude-opus-5-5`, fixed for the whole book and recorded in
  provenance. A change of model means redrafting. Confirmed by the maintainer.
- **Alternatives**: `claude-fable-5-2`, for more demanding reasoning at twice the token price; a mix
  of models (confuses perspective with model). The pilot checks quality and usage.

## Passage boundaries

- **Decision**: a fixed `passages.json`, drawn from the Greek, of roughly 8 to 20 verses each,
  covering every verse once, including the three absent ones.

## Draft everything before comparing

- **Decision**: finish all drafts for the book before any comparison.
- **Rationale**: Principle II, and no profile can be tuned to what others wrote.
- **Pilot**: a rehearsal. Its output lives under `pilot/`, and the passage is redrafted from
  scratch in the full run. A profile changed after the pilot gets a new version.

## Debate stop rule

- **Decision**: no round limit (the maintainer's instruction). Stop when a full round has no change
  of position and no new argument, after at least two rounds.
- **Alternatives**: the earlier five-round cap.

## Deciding what differs

- **Decision**: a moderator that never votes labels each non-identical verse and lists its disputed
  points. "Meaning" covers who
  or what, negation, number, time or aspect as expressed in English, logical relation, referent,
  word sense, textual reading and supplied content.

## Local lexical aids

- **Decision**: Dodson lexicon (CC0), the whole SBLGNT New Testament, the Swete Septuagint
  (CC BY-SA 4.0, github.com/nathans/lxx-swete). Lemma concordances are generated for the New
  Testament only: the Septuagint data has word forms without lemmas, so agents search it by form.
- **Deferred**: Abbott-Smith, which quotes older English versions that would need reliable removal.

## Textual variants

- **Decision**: variants come from the SBLGNT apparatus, which compares printed editions. No
  manuscript source is added, and notes make no manuscript claims.

## Conventions

As in the skill's `references/style.md`: supplied words in [brackets], lowercase divine pronouns,
contractions in dialogue only.

## What a majority is taken on

- **Decision**: each disputed point separately; the verse is composed from the winners.
- **Alternatives**: whole-verse wording (seven writers would rarely match).

## Consistency across passages

- **Decision**: a whole-book pass after finalizing, because each run starts with no memory.
