# 👻🛑 Shadow mode & the kill switch

A tiny refund agent that shows **staged autonomy**:

| Mode | Agent decides? | Agent acts? |
|---|---|---|
| `off` 🛑 | no | no (kill switch) |
| `shadow` 👻 | yes, logged | **no**: humans still act, we compare |
| `auto` 🤖 | yes | yes |

No API key needed: `fake_model()` stands in for the LLM.

## Run it
```bash
python agent.py                 # shadow mode -> agreement report
python killswitch.py auto       # promote
python agent.py                 # in terminal 1
python killswitch.py off        # in terminal 2 -> agent stops at the next step
pytest -v                       # the kill switch is tested in CI
```

## In GitHub Actions
Settings → Secrets and variables → Actions → **Variables** → `AGENT_MODE` = `off | shadow | auto`.
Change it and re-run the workflow: no code change, no redeploy.

## What broke (v1 → v2)
v1 read the flag **once at startup**, so flipping the switch mid-run did nothing, and a missing flag defaulted to `auto` (fail open).
v2 re-reads the flag **before every action** and **fails closed** (missing / unknown → `off`). See the commit history.

## Sources
- GitHub Docs: Store information in variables: https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-variables
- Martin Fowler: Feature Toggles: https://martinfowler.com/articles/feature-toggles.html
