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

## What improves over time

Crewgo uses corrections immediately. For example, if two workers interpreted “active user” differently, the lead settles the definition and reruns the comparison. A future assignment can include that definition check up front.

For optional project memory, add `/.crewgo/` to your local Git exclude file and tell the lead “Enable Crewgo project memory here” in each session where you want it. Only verified, reusable lessons go into `.crewgo/lessons.jsonl`. Inspect or remove that file to review or reset memory. Lessons cannot authorize actions. There is no background training or shared telemetry.

[Behavior checks](tests/behavior.md) · [Historical evaluation](RESEARCH.md)

## Interruptions

Say **stop all work** to halt the lead and request that workers stop. Some hosts cannot cancel running agents. The lead should tell you which workers may still be active. A timed-out launch reserves its assignment until the host resolves its status. A finished worker still counts toward the total you chose.
