# Labels, analysis scripts and coding instructions for "A Taxonomy of the Observability Signals Defined by 24 Agent Frameworks"

Authors: Arquimedes Canedo, Shrikant Hake, Chethan Grama

DOI: to be added on archiving.

This dataset accompanies the paper "A Taxonomy of the Observability Signals Defined by 24 Agent Frameworks". The study
found 9,455 observability signal definitions (spans, events, hooks, metrics, attributes and result fields) in the source
code of 24 open-source LLM agent frameworks, each pinned at a commit, and placed every definition in one of eight families
of a taxonomy (or in one of three not-placed codes) with a frozen codebook. Two coders (coder A and coder B, called coder 1
and coder 2 in the paper) coded every definition independently; adjudicators settled their disagreements. A GPT coder and
a Gemini coder coded every definition again from the same entries as a cross-vendor check; they set no final label.
Two further checks set no final label either: a check coder placed a stratified sample of 600 definitions, and a
confidence judge re-ruled 150 randomly sampled adjudicated disagreements.

The dataset holds:

1. one row per definition: where it is in the framework's public repository, its final family and how that was decided,
   coder A's and coder B's codes, and the GPT and Gemini coders' families;
2. the check coder's codes on its 600-definition sample and the judge's 150 re-rulings;
3. the corpus table (framework, repository, language, licence, pinned commit);
4. the codebook and the instructions of every coder, the adjudicators and the judge;
5. a script that recomputes the paper's label-based numbers from these files, with its recorded output.

## Files

| path | content | size |
|---|---|---|
| `data/labels.jsonl` | 9,455 lines, one JSON object per definition (nested attributes and flags) | 13.6 MB |
| `data/labels.csv` | the same 9,455 rows, flattened (attributes and flags as `attr_*`, `flag_*` columns) | 4.0 MB |
| `data/check_coder_600.jsonl`, `data/check_coder_600.csv` | the check coder's codes on its 600 sampled definitions, with the sampling design (stratum, weight) | 335 kB, 86 kB |
| `data/judge_150.jsonl`, `data/judge_150.csv` | the confidence judge's 150 re-rulings of adjudicated disagreements, with the original ruling | 52 kB, 21 kB |
| `data/corpus.csv` | 24 frameworks and 2 standards with repository, language, licence and pinned commit | 2.5 kB |
| `instructions/codebook-v1.md` | the frozen codebook (families, not-placed codes, attributes, decision rules R1 to R10, open design decisions) | 7 kB |
| `instructions/output_schema.md` | the output format every coder followed (enumerations of every field) | 1.4 kB |
| `instructions/coder_A_trial.md`, `instructions/coder_B_trial.md` | coder A's and coder B's instructions for the 96 trial definitions | 3 kB each |
| `instructions/coder_A_full.md`, `instructions/coder_B_full.md` | coder A's and coder B's instructions for the full run (batches of up to 200) | 4 kB each |
| `instructions/adjudicator.md` | the adjudicators' instructions | 2.7 kB |
| `instructions/crossvendor_coder_system_prompt.md` | the GPT and Gemini coders' system prompt and call settings | 2.9 kB |
| `instructions/check_coder.md` | the check coder's instructions | 4.3 kB |
| `instructions/judge.md` | the confidence judge's instructions | 2.9 kB |
| `scripts/reproduce.py` | recomputes the label-based numbers from `data/` and compares them with the reported values | 17 kB |
| `results/reproduce_output.txt` | the output of `scripts/reproduce.py` on this release | 9 kB |
| `CITATION.cff`, `LICENSE`, `LICENSE-CODE` | citation metadata and licences (see Licence) | |

## Field dictionary (`data/labels.jsonl`, `data/labels.csv`)

Rows are in the order of the study's final label file, not sorted. Keep this order if you rerun seeded analyses
(the Monte Carlo sensitivity analysis draws in row order).

Pointer to the definition (from extraction; not edited by the coders):

| field | meaning |
|---|---|
| `signal_id` | stable identifier of the definition, `<framework-prefix>-m<number>` |
| `framework` | framework name as in `data/corpus.csv` |
| `commit` | pinned commit of the framework's repository (a SHA prefix; 67 Pydantic AI rows give the full 40-character SHA of the same commit) |
| `kind` | `attribute`, `result` (a field of a result type), `event`, `hook`, `span`, `metric`, or `disputed` (the two extraction passes disagreed) |
| `name` | the definition's name as written in the code (a code identifier or a short label) |
| `anchor` | `file:line` at the pinned commit. The first path segment is the name of the cloned repository directory (for LangChain+LangGraph it is `langchain` or `langgraph`, selecting the repository); the rest is the path inside the repository |
| `emission_mode` | `native-default` (emitted by default), `native-optin` (emitted when enabled), `integration`, or `disputed` (the extraction passes disagreed) |
| `pilot` | `true` for the 96 trial definitions, coded with the trial instructions before the full run; `false` for the 9,359 full-run definitions |

Final label:

| field | meaning |
|---|---|
| `family` | final code: one of the eight families `EXE` (execution), `CTX` (context and grounding), `OUT` (outcomes), `ASR` (assurance), `RES` (resources), `GATE` (gate decisions and oversight), `IDA` (identity and authority), `HLT` (health symptoms), or a not-placed code `NOFIT` (no fit), `AMBIG` (ambiguous), `OUTSCOPE` (out of scope) |
| `decided_by` | `agreed` (coders A and B gave the same family; 8,724) or `adjudicated` (an adjudicator ruled; 731) |
| `adjudication_rule` | the codebook rule (`R1` to `R10`) the adjudicator cited; empty when agreed |
| `adjudication_reason` | the adjudicator's one-sentence reason; empty when agreed. Reasons may refer to "X" and "Y", the two codings the adjudicator saw without knowing which coder gave which |
| `adjudicated_for_coder` | whose coding the final label follows: `both` (agreed), `A` or `B` (the adjudicator sided with that coder), `neither` (the adjudicator chose a code neither coder gave) |
| `attributes`, `flags` | attributes and flags of the final label, taken from the coder whose family matches the final family; null for the 51 definitions where the adjudicator chose a family neither coder gave |

Coders:

| field | meaning |
|---|---|
| `family_A`, `family_B` | coder A's and coder B's primary code |
| `secondary_A`, `secondary_B` | their optional secondary family (null if none) |
| `rule_cited_A`, `rule_cited_B` | the decision rule(s) each coder cited, as written (`R1`, or a list such as `R2,R8`); the paper's per-rule agreement uses the first rule coder A cited |
| `attributes_A`, `attributes_B` | their attributes |
| `family_gpt`, `family_gemini` | the GPT coder's and the Gemini coder's primary code |
| `secondary_gpt`, `secondary_gemini` | their optional secondary family (the GPT coder never used one) |

Attributes (`attributes`, `attributes_A`, `attributes_B`; in the CSV `attr_<name>`, `attr_A_<name>`, `attr_B_<name>`):
`form`, `granularity`, `locus`, `vantage`, `timing`, `producer`, `version_identity`, `autonomy`, `gate_mode`,
`act_record`. Flags (`flags`; in the CSV `flag_<name>`): `hitl`, `concern`, `res_kind`, `version_kind`,
`eval_consumer`. Their values and meanings are defined in `instructions/codebook-v1.md` (sections 4 and 7) and
`instructions/output_schema.md`. Empty CSV cells are JSON nulls.

`data/check_coder_600.jsonl` / `.csv` (600 rows, in sample order):

| field | meaning |
|---|---|
| `signal_id` | the definition (join to `data/labels.*`) |
| `stratum` | sampling stratum: `agreed-<FAMILY>` (coders A and B agreed on that family; 40 each), `does-not-fit-agreed` (both gave a not-placed code; 140), `adjudicated` (140) |
| `stratum_size`, `stratum_sample` | size of the stratum when the sample was drawn and number sampled from it. The sample was drawn from the 9,359 full-run definitions only; the ten stratum sizes add up to 9,359 |
| `weight` | `stratum_size / stratum_sample`, used to weight the sample to the corpus |
| `family_check`, `secondary_check` | the check coder's primary code and optional secondary family |
| `rule_cited_check` | the rule(s) it cited |
| `attributes_check`, `flags_check` | its attributes and flags (CSV: `attr_check_*`, `flag_check_*`) |

`data/judge_150.jsonl` / `.csv` (150 rows, in the order judged):

| field | meaning |
|---|---|
| `signal_id` | the adjudicated definition (join to `data/labels.*`) |
| `adjudicated_family` | the original adjudicator's family (the final label) |
| `adjudicator_side` | whose coding the original adjudicator followed: `A`, `B` or `neither` (same as `adjudicated_for_coder`) |
| `judge_family` | the judge's family |
| `judge_rule` | the rule the judge cited |
| `judge_agrees_with` | `X`, `Y` or `neither`: the anonymised coding the judge sided with |
| `judge_X_is_coder` | which coder (`A` or `B`) was shown to the judge as coding X; Y was the other |
| `judge_side` | `judge_agrees_with` mapped to `A`, `B` or `neither` |
| `judge_confidence` | `high`, `medium` or `low`, as defined in `instructions/judge.md` (the judge never chose `high`) |
| `judge_reason` | the judge's one-sentence reason |

`data/corpus.csv`: `framework`, `type` (`framework` or `standard`; the two standards supplied definitions for extraction
but do not contribute to the family counts), `repository_url`, `language`, `licence` (the framework's licence as recorded
at pinning), `pinned_commit`.

## Reproducing the numbers

```
python scripts/reproduce.py
```

Python 3.8 or later, standard library only. The script compares each number with the value reported in the study's
results files and exits with status 1 on any mismatch. What reproduces what:

| section of the output | released files used | numbers |
|---|---|---|
| 1-6 | `labels`, `corpus` | family counts and shares; presence of each family per framework; outcome definitions in evaluation paths (an anchor whose file or directory name contains `eval`); Cohen's kappa and percent agreement for every pair of coders; family shares under the five codings (final, A, B, GPT, Gemini) |
| 7 | `labels` (`rule_cited_A`) | agreement by the rule coder A cited first |
| 8 | `check_coder_600`, `labels` | check coder vs final label, coder A and coder B (unweighted and weighted to the corpus); agreement per stratum; coder A vs coder B on the sample |
| 9 | `judge_150`, `labels` | the judge's same-family count and family kappa; agreement on which coder to side with (raw, expected, kappa); confidence; where the changed rulings went; the execution share change if the judge's net change is scaled to all adjudicated definitions |

Recorded result (`results/reproduce_output.txt`): 146 of 146 checks match. Headline values:

| number | value |
|---|---|
| definitions, frameworks | 9,455 in 24 |
| execution share (final labels) | 59.3% |
| not placed | 617 (6.5%): 154 no fit, 261 ambiguous, 202 out of scope |
| frameworks with no outcome definition | 11 (under each of the five codings) |
| frameworks with no assurance definition | 17 |
| frameworks with no health definition | 7 |
| outcome definitions in evaluation paths | 154 of 267; the other 113 are 1.2% of all definitions, in 6 frameworks |
| coder A vs coder B | 92.3% agreement, kappa 0.874 (full-run definitions only: 92.2%, 0.873) |
| GPT vs final, Gemini vs final | kappa 0.709, 0.793 |
| execution share under final, A, B, GPT, Gemini | 59.3, 59.9, 60.7, 51.5, 62.8% |
| check coder vs final label (600, unweighted) | 74.3%, kappa 0.716; per stratum: 90% where both coders said outcomes, 68% assurance, 69% not placed, 48% adjudicated |
| judge vs adjudicator (150) | same family on 101; family kappa 0.622; side kappa 0.41 (67.3% raw, 44.9% expected) |

The released files are also enough to rerun the study's sensitivity analyses of the adjudicated labels: the Monte Carlo
redistribution (which builds its transition model from `judge_150` and its harsh variant from `rule_cited_A`, seeded
numpy draws over the rows in file order) and the coder-weighting and judge-extrapolation parts of the sensitivity
analysis (from `check_coder_600` weights and strata). Both were rerun from these files alone and gave results identical
to the study's. Those two scripts are not part of the release; their inputs are.

The script recomputes from the stored labels; it makes no model calls. Rerunning the coders would not reproduce the
labels exactly.

## What is not included, and why

- Code excerpts. The excerpts the coders read are third-party code under each framework's licence. Every definition can
  be read in the framework's public repository at `anchor` (`file:line`) at the pinned commit in `data/corpus.csv`.
- The extraction agents' descriptions of each definition, which the coders read alongside the excerpt, and the
  extraction agents' instructions. They are not released, so an outside reader can check a label against the code but
  cannot see the description the coder read.
- The models' raw answers (rationales, no-fit reasons, the coders' confidence, the cross-vendor coders' retries and
  explanatory text). Only the codes, the cited rules and, for the adjudicators and the judge, their one-sentence reasons
  are released.
- The GPT and Gemini coders' earlier runs on the 600 check rows (used in the paper for repeatability), and the subtype labels of 400 sampled
  execution definitions (an exploratory analysis in the paper's disclosures).
- Scripts that ran the coders or built the batches; they depend on the study's working files.

Edits made to the instructions for release:

- Coder, check coder, adjudicator and judge instructions: absolute local file paths were replaced by the placeholders `<study>\` (the study
  folder) and `<scratch>\` (a scratch folder). The instructions refer to files that are not part of this release (the
  coders' input batches, an output validator script).
- Codebook: the title's reference to a working note and the header's and footer's reference to the protocol file name
  were reworded; a sentence, a table column and section 8 that map the codes to the numbering of an earlier, unpublished
  slide deck were removed. Sections 1 to 7 are otherwise verbatim. The coders saw the unedited text.
- Cross-vendor system prompt: taken from the run script, with the coder letter annotated; the codebook and schema are
  shown as the placeholders `{codebook}` and `{schema}`.

## Licence

Copyright (c) 2026 Siemens.

- data (`data/`), instructions (`instructions/`), results and documentation: Creative Commons Attribution 4.0
  International (CC-BY-4.0), see `LICENSE`;
- scripts (`scripts/`): MIT, see `LICENSE-CODE`.

The licences cover the labels and documents written for the study. Framework names, file paths and code identifiers in
`name` and `anchor` refer to the frameworks' own repositories, which remain under their own licences (`data/corpus.csv`).

## Citation

See `CITATION.cff`. Please cite the paper as well when it is published.
