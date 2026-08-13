# Security Policy

Being straight about what this is: ChatterEcon is a **research repository** — an
experiment in emergent agent communication, not a service or a library anyone
runs in production. There is no server, no user data and no deployment. So the
realistic security surface is small, and this file is mostly about who to tell
if you find something that matters anyway.

## What could still go wrong

- **Dependencies.** The project pulls a normal Python stack (`pyproject.toml`,
  `uv.lock`). A vulnerability in one of those is worth reporting even though it
  is not my code.
- **API keys.** The live milestones call paid model APIs. Keys are read from the
  environment and from a local `.env` you create — `.env.example` shows the
  shape, and `.env` is git-ignored. If you ever see a real key committed, that is
  a bug; tell me.
- **The offline test path.** The test suite runs against a mock LLM with no key
  and no network, on purpose. If a code path in `tests/` reaches the network, it
  is a leak worth flagging.

## Reporting

Email **9637843238max@gmail.com** with what you found and how to reproduce it.
For anything involving a leaked credential or something that could harm a user,
please email rather than open a public issue.

I maintain this in my own time, so I cannot promise a schedule — but I will
acknowledge a real report within a few days and act on it.

## Not in scope

Bugs in the analysis, the statistics, or the conclusions are welcome, but they
belong in a regular issue, not here — see `CONTRIBUTING.md`. This file is only
for security-relevant problems.
