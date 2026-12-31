# Crewgo

[![Check Crewgo](https://github.com/j33v4nz/crewgo/actions/workflows/test.yml/badge.svg)](https://github.com/j33v4nz/crewgo/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Plan a team of AI agents, approve the assignments, and get one checked result.**

Crewgo is a skill for Codex and Claude Code. It asks about ambiguous goals before assigning work, identifies which tasks can run in parallel, and recommends a team size. You can keep the work solo or approve a team. The lead checks how the pieces fit together.

[How it works](HOW-IT-WORKS.md) · [Skill instructions](skills/crewgo/SKILL.md) · [Behavior tests](tests/behavior.md) · [Contributing](CONTRIBUTING.md)

## Quick start

With Node.js and the [Skills CLI](https://github.com/vercel-labs/skills), run this in your project and choose your agent when prompted.

```sh
npx skills add j33v4nz/crewgo --skill crewgo
```

Prefer a local checkout? Use the [shell installer](#install-and-portability) instead.

Start a fresh session. In Codex use `$crewgo`. In Claude Code use `/crewgo`.

```text
$crewgo Plan only. Two customers can book the same appointment.
Show how you would divide the fix and prove it works.
```

A possible plan is one lead and one tester. The lead fixes the reservation logic while the tester prepares simultaneous requests. The final check requires one saved booking, one confirmation and one conflict. **Plan only** stops before any workers start.

## Choose how to work

| Mode | Use it when | Example |
| --- | --- | --- |
| Solo | One person can finish faster | Fix a typo in a heading |
| Swarm | Several questions can be answered independently | Compare pricing and accessibility |
| Hierarchy | Specialists need a shared decision first | Build a calendar and API around one time format |
| Relay | A later step depends on a finished result | Draft an article, then verify its quotes |

Headcount excludes the lead. Actual delegation requires host support and may increase usage. Without delegation tools, Crewgo can prepare assignments or work solo.

## What happens when a plan changes?

If an upstream data format changes, Crewgo sets aside the checks that used the old format. An available tester can prepare new cases while the original writer corrects the export. A timed-out writer keeps ownership until the lead can establish whether it stopped. For consequential changes the lead asks an authorized independent reviewer to test the strongest counterexample before sign-off.

Crewgo checks what each worker can actually access. A reviewer with only sample rows can verify a formula. Verifying yesterday’s live dashboard still requires someone with approved access to the underlying data.

## Example brief

> $crewgo Build a booking app with a timezone-aware calendar, a reservation API and end-to-end tests. Use hierarchy 3. Wait for my approval of the brief.

| Owner | Responsibility | Proof of completion |
| --- | --- | --- |
| Lead | Define the time format and own integration | A booking made in one zone appears at the correct local time in another |
| Calendar specialist | Build slot selection and display in the UI | Show local times and handle a rejected slot |
| Reservation specialist | Own storage and booking endpoints | Reject competing bookings for one slot |
| Timezone test specialist | Own browser tests and fixtures | Cover a daylight-saving transition and a duplicate attempt |

The lead settles the shared format first. All three can then work in parallel. The test specialist runs the suite against the integrated app.

In this example the lead waits because you requested approval. Normally, choosing the team authorizes the lead to post the brief and start. Say **plan only** for a proposal without execution.

## Install and portability

On macOS or Linux, clone the repository and choose one installation command.

```sh
git clone https://github.com/j33v4nz/crewgo.git
cd crewgo
```

| Host | Install | Invoke |
| --- | --- | --- |
| Codex | `sh install.sh codex` | `$crewgo` |
| Claude Code | `sh install.sh claude` | `/crewgo` |
| Both | `sh install.sh both` | Use the command for the current host |

Start a fresh session. The installer links the same source folder, detects conflicts and leaves existing unrelated entries alone. Keep the project in place. To uninstall, remove only the Crewgo links you installed at `~/.agents/skills/crewgo` or `~/.claude/skills/crewgo` after verifying their targets.

For another Agent Skills host, copy [the crewgo directory](skills/crewgo/) into its skills directory. Include the [MIT license](LICENSE) with copies you distribute. For a plain chat agent, paste [SKILL.md](skills/crewgo/SKILL.md) below the YAML header as instructions and append the task. The host must provide delegation tools and permission for real launches. A text-only host can prepare handoff briefs.

For a linked checkout, review incoming changes and use `git pull --ff-only` to update. Restart the agent session after updating.

## Optional tools

The core workflow uses Markdown. The two local helpers need Python 3.10 or later and use the standard library. They run only when invoked. Run from your project root using the installed script paths.

- [Compare plans](skills/crewgo/references/estimates.md) estimates elapsed minutes and model usage from inputs you supply. Missing rates produce an unknown cost. The calculator cannot see your account or enforce a spending cap.
- [Project memory](skills/crewgo/scripts/lessons.py) requires Git and macOS or Linux. It keeps an append-only local history of verified lessons. A failed replay deactivates the affected lesson.

## What improves over time

Crewgo uses corrections immediately. For example, if two workers interpreted “active user” differently, the lead settles the definition and reruns the comparison. A future assignment can include that definition check up front.

For optional project memory, add `/.crewgo/` to your local Git exclude file and tell the lead “Enable Crewgo project memory here” in each session where you want it. Only verified, reusable lessons go into `.crewgo/lessons.jsonl`. Inspect or remove that file to review or reset memory. Lessons cannot authorize actions. There is no background training or shared telemetry.

From a linked Codex installation, inspect active lessons and the counts of helpful and neutral replays with this command in the project root.

```sh
python3 ~/.agents/skills/crewgo/scripts/lessons.py list
```

Crewgo reads the five most recently used active lessons by default. Use the command above for the complete active list, or append `--limit 5` for a short view. Counts describe recorded replays only. The helper refuses tracked, unignored, linked or malformed storage. You control what is recorded. Keep sensitive content out of lesson text.

## Evidence and limitations

[Section tests and timings](benchmarks/sections/README.md) · [Three-way work sample](benchmarks/README.md) · [Behavior checks](tests/behavior.md) · [Historical evaluation](RESEARCH.md)

The [section-by-section evaluation](benchmarks/sections/README.md) covers every workflow stage, a live two-worker handoff and an installed replay. The shorter instructions passed 18 of 18 known scenarios in one retest. Results include the earlier miss.

In a first work sample, solo, ordinary delegation and Crewgo each passed all ten checks on two small functions. We found no correctness advantage for those jobs. Choose solo for work that simple. The installer and helper tests run on macOS and Linux. Host selection, live interruption handling and actual usage costs depend on the host and require separate evaluation.

## Interruptions

Say **stop all work** to halt the lead and request that workers stop. Some hosts cannot cancel running agents. The lead should tell you which workers may still be active. A timed-out launch reserves its assignment until the host resolves its status. A finished worker still counts toward the total you chose.
