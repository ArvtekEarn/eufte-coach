# eufte-coach

Free Agent Skill to practise the EPSO written test (EUFTE): practice assignments from an EU document, and marking
against the five published written-communication anchors, with a checker script. Unofficial; not affiliated with EPSO.

Install (when public): `npx skills add ArvtekEarn/eufte-coach` or copy `skill/eufte-coach` into `~/.claude/skills/`.
Try the checker: `python3 skill/eufte-coach/scripts/eufte_check.py tests/data/weak.txt --source tests/data/source.txt --assignment tests/data/task.txt`
Tests: `python3 -m unittest discover -s tests`. MIT.
