# slurm-tools

Three Rich-based CLI tools for a Slurm cluster, each a standalone
[PEP 723](https://peps.python.org/pep-0723/) `uv` script (`rich>=13` only), plus a
shared watch-loop module.

| Script | What it shows | Data source |
| --- | --- | --- |
| `squeuep` | Queue as a Rich table, array tasks folded, optional `--timeline` Gantt and `-g` per-user summary | `scontrol show job -o`, `sacct` |
| `sinfop` | Cluster capacity: per-node CPU / memory / load / reason, with usage bars | `scontrol show node -o` |
| `susage` | Daily CPU-hour calendar (default), single-day view, and fair-share table (`-s`) | `sacct`, `sshare` |
| `watchui.py` | Shared `-w/--watch` frame loop used by `squeuep` and `sinfop` | `rich.live` |

## Requirements

- `uv` on `PATH` (the scripts use `#!/usr/bin/env -S uv run --quiet --script`)
- Python >= 3.9 (syntax kept 3.9-compatible; dependencies are resolved by `uv`)
- Slurm CLI tools available on the machine where the scripts run

## Usage

```bash
# Queue of your jobs, auto-refreshing every 2s
squeuep -w 2
squeuep -u alice -t PD
squeuep -c id,name,state,elapsed,partition
squeuep --timeline 48 -u all
squeuep -g

# Cluster capacity
sinfop
sinfop --json | jq '.[0]'

# Usage calendar and shares
susage
susage -u alice -d 30
susage --day 2026-12-11
susage -s
```

Deploy to a login node (copy all four files to the same directory):

```bash
scp squeuep sinfop susage watchui.py host:~/.local/bin/
ssh host 'chmod +x ~/.local/bin/{squeuep,sinfop,susage}'
```

## Development

```bash
ruff check  --stdin-filename squeuep.py - < squeuep
ruff format --stdin-filename squeuep.py - < squeuep
ruff check watchui.py
```

Lint config lives in `ruff.toml`; scripts have no `.py` suffix so they are checked
via `--stdin-filename`. See `AGENTS.md` for detailed behavior and design notes.
