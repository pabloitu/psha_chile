# Transition to a coordinator project (prepared 5 Dec)

Do it after the open tasks close. Nothing here deletes anything.

## Steps
1. Close the open work: every session's last report written (IS_05, IF_05 choice, GMM_02, CAT note, HAZ).
2. Each session writes its handoff (prompt below), into its own `orchestration/<FILE>.md`.
3. The orchestrator (claude.ai chat) writes `orchestration/HANDOFF_orchestrator.md`, brings DECISIONS / QUESTIONS / PLAN / STATUS up to date, and copies the claude.ai project docs and project memory into `docs/legacy_project/`.
4. Run the checks and backups below; commit; tag.
5. New project: upgrade the classic project (reversible; read `UPGRADE-NOTES.md`) or start one. Instructions (≤ 16 000 characters): the working rules, and "read `psha_chile9/CLAUDE.md` and `orchestration/` first". Threads that need data, runs or rs1 run on pansito (Work locally; Remote Control on; they do not load project memory, so the repo files are the record).
6. First thread, read only: the audit. It reads the handoffs and answers control questions (D-IF-14, Q-94's default, why not rs28, the state of IS_05). Wrong answers mean a file is missing something; fix before going on.
7. Keep the old project, this chat and the session transcripts for two weeks at least.

## Handoff prompt for each session (replace <FILE>)
```
Handoff before moving this project (date). Start no new work. Add "## State at handoff (date)" at the end of orchestration/<FILE>.md:
1. Done since your last report: run ids, paths.
2. In progress or half done: what, where, what is left.
3. Everything tried in trials/ or interactively and not in a report: what, path, what it showed, kept or dropped; include checks done with Pablo only in this chat.
4. What Pablo said in this conversation and not in orchestration/DECISIONS.md: word for word, dated.
5. Open questions; requests to other sessions.
6. What a new session needs to continue without this conversation: pitfalls, commands, environments, hosts.
Write only in that file. Last chat line: "Handoff written to orchestration/<FILE>.md."
```

## Programmatic (run from /data/PyCharmProjects/psha_chile/psha_chile9)
```bash
# sessions still without a handoff
grep -L "## State at handoff" orchestration/{CAT,CR,CSN,FIG,GMM,HAZ,IF,IS,BEM}.md

# indexes for the audit
find runs -name run.yaml | sort > orchestration/RUNS_index.txt
ls -1 trials > orchestration/TRIALS_index.txt
grep -n "^- \[ \]" orchestration/PLAN.md > orchestration/OPEN_items.txt
grep -n ",proposed" data/raw/catalog/manual/overrides_A6.csv >> orchestration/OPEN_items.txt

# session transcripts: back up outside the repo (they may quote restricted data; never commit them)
mkdir -p ~/backup/claude_sessions_$(date +%F)
cp -r ~/.claude/projects/*psha* ~/backup/claude_sessions_$(date +%F)/

# tests still pass
python -m pytest -q tests

# commit and tag (Pablo)
git -C .. status --short
git -C .. add -A psha_chile9 && git -C .. commit -m "psha9: state before the coordinator project"
git -C .. tag pre-coordinator-$(date +%F)
```
Check that `data/restricted/` stays out of the commit (`git -C .. check-ignore -v psha_chile9/data/restricted`).
