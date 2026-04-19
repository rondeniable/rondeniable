# notion-todo-search

A one-shot Python agent, built on the Claude Agent SDK, that scans recent Notion
meeting notes and extracts action items assigned to Ron. Read-only: it prints a
markdown summary to stdout and does not write to Notion. A separate agent will
handle pushing items into a Notion task database later.

## Requirements

- Python 3.10+
- Node.js (to run `@notionhq/notion-mcp-server` via `npx`)
- An Anthropic API key
- A Notion internal integration token, with each meeting-notes page or parent
  database shared to the integration

## Setup

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# fill in ANTHROPIC_API_KEY and NOTION_TOKEN
```

Create the Notion integration at
<https://www.notion.so/profile/integrations>, copy the secret into
`NOTION_TOKEN`, then open each meeting-notes page (or the database that
contains them) in Notion and share it with the integration via `...` →
`Connections`.

## Run

```sh
set -a; source .env; set +a
python main.py
```

Output is a markdown list grouped by source page, with URLs, due dates (when
explicit), and one-line context per action item.

## Configuration

All optional, via env vars:

| Var             | Default              | Meaning                                 |
| --------------- | -------------------- | --------------------------------------- |
| `USER_NAME`     | `Ron`                | Whose action items to collect           |
| `LOOKBACK_DAYS` | `7`                  | How far back to scan meeting notes      |
| `CLAUDE_MODEL`  | `claude-sonnet-4-6`  | Model for the Agent SDK                 |

## Cron

Cron does not inherit your shell env, so wrap the run in a script that loads
`.env` first. Example `run.sh`:

```sh
#!/usr/bin/env bash
cd "$(dirname "$0")"
set -a; source .env; set +a
source .venv/bin/activate
exec python main.py
```

Then in `crontab -e`, run every weekday at 8am and append output to a log:

```
0 8 * * 1-5 /path/to/rondeniable/agents/notion-todo-search/run.sh >> /path/to/rondeniable/agents/notion-todo-search/action-items.log 2>&1
```

## Next

A second agent will read this agent's output (or re-derive it) and create rows
in your Notion task database.
