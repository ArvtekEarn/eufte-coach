# eufte-coach — spec (Lab #31, GO 4 Dec 2026 15:58)

**What:** free Agent Skill (Claude Code / Claude.ai) that sets practice assignments for the EPSO written test
(EUFTE, "free-text essay on EU matters") and marks answers against the five published anchors, with a stdlib
checker script that gives facts (sentence length, filler, signposting, copied share from the source, source terms
used, figures not in the source, named audience addressed). EN/FR/DE.

**Facts checked on the source (AD5 notice EPSO/AD/427/26, OJ C/2026/711 + amendment C/2026/3362):**
40 minutes, language 2, scored 0-10, pass 5/10, weight 15 % of final score; documentation on an EU topic published
in advance and given again in the test; "neither a language test nor a test of factual knowledge", marked on
anchors published by EPSO. 1,490 places sought; essays marked only for ~1.5× that (≈2,235) from the preliminary
ranking. 170,000+ applied (EPSO). The anchors' exact wording comes from EPSO pages now moved (site migration Nov
2026); wording confirmed against EPSO's written-test sample page and FAQ (4 Dec 2026).

**Why this form:** no server, no account, no data held, €0 to run. EU Training sells human essay feedback
(coaching €165/h); its AI coach is only "planned". Free tool now; a paid tier is only possible if he isn't a candidate
or EU staff (Art. 12b) — not planned.

**Use for him now:** if he passes AD5 Part 1, he sits this exact test in 2027 (study agent can use the skill).

## v1 (built 4 Dec)
- `skill/eufte-coach/SKILL.md` — modes A (set assignment) and B (mark), rules, output format.
- `skill/eufte-coach/rubric.md` — 5 anchors × 0/1/2 (our descriptors), notice facts.
- `skill/eufte-coach/assignments.md` — 6 assignment patterns, our own wording.
- `skill/eufte-coach/scripts/eufte_check.py` — deterministic checks; 7 tests on synthetic texts (`tests/`).

## Out
EPSO's own sample items or past documentation copied in; predictions of real marks; any paid tier; posting in
candidate forums in his name.

## Launch (his yes 4 Dec 16:11: "Public, free") and kill rule
Public repo under ArvtekEarn + skill directories, same as malt-replies. Kill: <30★ and no issue by 31 Mar 2027
(the season follows AD5 Part 2 invitations, so the clock is longer than the 6-week rule).

## Exposure
He is an EPSO candidate: a free, unsigned tool built only on published facts is low risk, but it is still EPSO prep
under an org he controls. His call before public.

## Directory edition (8 Dec 2026)
Branch `directory`: no script and no tests (Anthropic's plugin directory refuses scripts from unverified
organisations). SKILL.md tells Claude to make the same measurements itself. Keep it in step with `main`.
