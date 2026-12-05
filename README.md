# eufte-coach

Free Agent Skill to practise the EPSO written test (EUFTE): practice assignments from an EU document, and marking
against the five published written-communication anchors, with a checker script. Unofficial; not affiliated with EPSO.

Install: `npx skills add ArvtekEarn/eufte-coach`, or in Claude Code `/plugin install eufte-coach --marketplace ArvtekEarn/arvtek-skills`, or copy `skill/eufte-coach` into `~/.claude/skills/`.

**Claude.ai (web, desktop app; Free plan too):** download [`eufte-coach.zip`](https://github.com/ArvtekEarn/eufte-coach/releases/latest/download/eufte-coach.zip), then in Claude: Customize → Skills → **+** → Upload a skill. Code execution must be on (Settings → Capabilities).
Try the checker: `python3 skill/eufte-coach/scripts/eufte_check.py tests/data/weak.txt --source tests/data/source.txt --assignment tests/data/task.txt`
Tests: `python3 -m unittest discover -s tests`. MIT.
