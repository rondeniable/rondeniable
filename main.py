import asyncio
import os
import sys

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query

LOOKBACK_DAYS = int(os.environ.get("LOOKBACK_DAYS", "7"))
USER_NAME = os.environ.get("USER_NAME", "Ron")
MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-6")

SYSTEM_PROMPT = f"""You are a personal assistant for {USER_NAME}.
Your job: find action items assigned to {USER_NAME} in recent Notion meeting notes.

Meeting notes may contain:
- Explicit "Action Items" sections with to-do checkboxes.
- Free-form transcriptions where commitments are stated naturally
  (e.g. "{USER_NAME} will follow up with the vendor", "{USER_NAME} to draft the spec by Friday").
- Notion person-properties set to {USER_NAME}.

Only include an item when {USER_NAME} is clearly the owner. Exclude items owned by
other people, and exclude items that only mention {USER_NAME} in passing.
Do not invent due dates — report only dates stated explicitly in the notes.
"""

USER_PROMPT = f"""Search Notion for meeting notes edited in the last {LOOKBACK_DAYS} days,
read each one, and extract every action item owned by {USER_NAME}.

For each action item, report:
- Source page title and URL
- The action item text (verbatim or lightly cleaned)
- Explicit due date, if any
- One-line context (what the meeting was about)

Group the final output as a markdown list by source page.
If no action items are found, say so explicitly.
"""


def build_mcp_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for key in ("NOTION_TOKEN", "OPENAPI_MCP_HEADERS"):
        value = os.environ.get(key)
        if value:
            env[key] = value
    return env


async def main() -> None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ERROR: ANTHROPIC_API_KEY is not set", file=sys.stderr)
        sys.exit(1)

    mcp_env = build_mcp_env()
    if not mcp_env:
        print(
            "ERROR: set NOTION_TOKEN (or OPENAPI_MCP_HEADERS) for the Notion MCP server",
            file=sys.stderr,
        )
        sys.exit(1)

    options = ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        model=MODEL,
        mcp_servers={
            "notion": {
                "command": "npx",
                "args": ["-y", "@notionhq/notion-mcp-server"],
                "env": mcp_env,
            }
        },
        allowed_tools=["mcp__notion__*"],
        max_turns=20,
    )

    async for message in query(prompt=USER_PROMPT, options=options):
        if isinstance(message, ResultMessage):
            print(message.result)


if __name__ == "__main__":
    asyncio.run(main())
