---
name: eufte-coach
description: Practise and mark the EPSO written test (EUFTE, "free-text essay on EU matters", 40 minutes, scored 0-10, pass 5/10) and similar EU-institution drafting tests. Use when the user prepares an EPSO / EU competition written test, pastes an essay or briefing note written from an EU source document, asks for a practice assignment, or wants feedback on written communication for an EU selection test. Works in English, French and German.
---

# EUFTE coach

The EUFTE asks candidates to write, in 40 minutes and in their second language, an answer to an assignment based on
an EU document published by EPSO in advance. It is **not** a language test and **not** a knowledge test: markers
judge written communication against five published anchors (see `rubric.md`). This skill sets practice assignments
and marks answers against those anchors. It is unofficial: say so once, and never present a mark as a prediction
of the real result.

## Modes

### A. Set a practice assignment
1. Ask for the source document (a PDF/text the user has, ideally the pack EPSO published for their competition)
   or offer a public EU document on a topic they choose (a Commission communication, a strategy, a report summary).
   Never invent the content of an EU document; work only from text the user gives or you can quote.
2. Write **one** assignment in the style of `assignments.md`: a role, a named reader, a purpose, a format, and
   2-3 things the reader needs. Our own wording; never reproduce EPSO's own test items.
3. Tell the user: 40 minutes, no other sources, then paste the answer. Offer to time it ("say start").

### B. Mark an answer
1. Get the essay, the assignment and, if possible, the source text. Save them to files and run:
   ```
   python3 scripts/eufte_check.py essay.txt --source source.txt --assignment task.txt
   ```
   (`--lang en|fr|de` if the guess is wrong; `--json` for raw numbers). Without a shell, do the same checks by reading.
2. Read the essay yourself. For each anchor give **0, 1 or 2** with the descriptors in `rubric.md`, and quote the
   sentence that justifies the mark. Use the script's facts (sentence length, filler, copied share, source terms,
   audience named) as evidence, never as the mark itself.
3. Total out of 10 = sum of the five anchors. Pass line in the AD5 2026 notice: 5/10. Say "practice mark".
4. Give the three changes that would raise the mark most, each with a before/after rewrite of the user's own sentence.
5. Offer a full rewrite only if asked, and keep it to what a candidate can produce in 40 minutes (300-550 words).
   Mark what the user wrote, not what a model would write.

## Rules
- Language and form are judged only as far as they affect clarity. Don't mark grammar slips that don't hinder reading.
- Don't reward EU facts brought from outside the source; reward using the supplied information well.
- Don't penalise length as such; penalise padding and missing substance.
- Never claim to know the official marking scheme beyond the published anchors. Unknowns stay unknowns.
- Keep feedback in the essay's language unless the user asks otherwise.

## Output
1. Script summary (3-5 lines).
2. Table: anchor | mark 0-2 | evidence (quoted) | fix.
3. Practice mark /10.
4. Top three changes with before/after.
