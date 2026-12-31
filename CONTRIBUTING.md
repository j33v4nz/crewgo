# Contributing to Crewgo

Crewgo is a portable instruction file. Keep the core workflow usable without a server, API key or package manager.

## Report a problem

Include the host and version, a short reproducible prompt, what you expected and what happened. For delegation issues, include the approved worker count and the number that actually started. Remove private data, credentials and local paths before sharing.

## Test a change

Edit [SKILL.md](skills/crewgo/SKILL.md) for behavior or [install.sh](install.sh) for installation. Run these checks from the repository root on macOS or Linux with Python 3 installed.

```sh
sh -n install.sh
python3 -m unittest discover -s tests -v
```

Installer and helper tests use temporary homes, local Git repositories and synthetic inputs. They cannot establish model behavior. For execution comparisons, use the [benchmark protocol](benchmarks/README.md) and preserve failures.

For a skill change, run the relevant [behavior checks](tests/behavior.md) and try this prompt in a fresh session.

> Use Crewgo to plan a workshop for 20 people. Compare the schedule and budget. Plan only.

Choose **swarm 2** if asked. Check that the lead describes two distinct roles and stops before launching workers. Try a second case from the [red-team scenarios](RESEARCH.md#red-team-pass) relevant to your change.

In a pull request, include the problem, the smallest change that addresses it and the checks you ran. Distinguish simulated responses from observed worker launches.
