# PaperLedger Plugin & Skill Bundle

Verified academic literature research plugin and portable skill bundle for **Google Antigravity**, **Cursor**, **VS Code**, **Claude Code**, **Claude Desktop / Claude.ai**, **ChatGPT**, **DeepSeek Harness**, and other MCP-compatible AI agents.

PaperLedger searches **OpenAlex, PubMed, Europe PMC, Cochrane Reviews, arXiv, OpenReview, and Crossref**, reads full open-access PDFs asynchronously, cites exact PDF pages, and exports exact, hallucination-free bibliographies (**APA 7th, IEEE, Harvard, Vancouver, BibTeX, and RIS**) directly from verified source metadata.

- **Website:** https://paperledger.my
- **Hosted MCP Endpoint:** `https://paperledger.my/mcp`
- **Auth:** OAuth 2.1 with PKCE (`S256`) and RFC 7591 dynamic client registration, or scoped Bearer API tokens (`pl_live_...`) created inside **Connect Your AI** at https://paperledger.my
- **Pricing:** Free tier (150 weekly credits, no card required), optional **BYOK** (bring your own API key at \$0 PaperLedger cost), and optional Pro/Gene plans. Five read/search/export tools cost **0 credits**.

## What Is Included

| Path | Purpose |
| --- | --- |
| `.antigravity-plugin/plugin.json` | Google Antigravity Marketplace plugin manifest |
| `mcp_config.json` | Antigravity native remote HTTPS MCP server (`https://paperledger.my/mcp`) |
| `rules/AGENTS.md` | Always-on Antigravity routing rule so the AI checks PaperLedger automatically |
| `skills/paperledger-research/SKILL.md` | Core 4-step workflow skill + `references/mcp-tools-reference.md` |
| `skills/paperledger-literature-review/SKILL.md` | End-to-end verified literature review workflow skill |
| `assets/logo.svg` | 128x128 brand icon (Light and Dark theme legible) |
| `.claude-plugin/plugin.json` | Claude Code plugin manifest |
| `.cursor-plugin/plugin.json` | Cursor plugin manifest |
| `.cursor/rules/paperledger.mdc` | Copy-ready Cursor research routing rule |
| `.mcp.json` | Cross-client remote HTTP MCP server config |
| `dsh/package.json` | DeepSeek Harness bundle manifest (MCP client, locale, icon) |
| `dsh/cordis.patch.yml` | DeepSeek Harness MCP connection definition |
| `dsh/docs/DETAIL.md` | DeepSeek Harness plugin detail and usage notes |

## Quick Install

### Google Antigravity

Install from the Antigravity Marketplace (once listed) or directly from the CLI:

```bash
# Once published to the Marketplace:
agy plugin install paperledger@antigravity-plugins-partners

# Or install directly from a local clone:
git clone https://github.com/Leakyli/paperledger-plugin.git
agy plugin install ./paperledger-plugin
```

After enabling, approve the browser OAuth 2.1 sign-in prompt to link your PaperLedger account. No JSON editing or manual API keys required.

### Cursor

1. Click to add the hosted MCP server:
   [Add PaperLedger to Cursor](cursor://anysphere.cursor-deeplink/mcp/install?name=paperledger&config=eyJ0eXBlIjoiaHR0cCIsInVybCI6Imh0dHBzOi8vcGFwZXJsZWRnZXIubXkvbWNwIn0%3D)
2. Optionally copy `.cursor/rules/paperledger.mdc` into your project's `.cursor/rules/` folder so Cursor prefers PaperLedger whenever you ask for papers, DOIs, or citations.

### VS Code

Click to register the hosted MCP server:
[Add PaperLedger to VS Code](vscode:mcp/install?%7B%22name%22%3A%22paperledger%22%2C%22type%22%3A%22http%22%2C%22url%22%3A%22https%3A%2F%2Fpaperledger.my%2Fmcp%22%7D)

### Claude.ai, Claude Desktop & ChatGPT

1. Open **Settings -> Connectors / Apps -> Add custom connector**.
2. Paste `https://paperledger.my/mcp` and click **Approve**.
3. *(Optional)* Paste the routing rule from `.cursor/rules/paperledger.mdc` (below the frontmatter) into your **Custom Instructions** so your assistant uses PaperLedger automatically without being reminded.

### Claude Code / Codex CLI / Agent Skills

Use the hosted MCP config in `.mcp.json` (or copy `skills/paperledger-research` and `skills/paperledger-literature-review` into your agent's skills directory). For headless CLIs, create a scoped Bearer token (`pl_live_...`) with a daily credit cap in **Connect Your AI -> Manual & Tokens** on https://paperledger.my.

### DeepSeek Harness (DSH)

Native DeepSeek Harness support lives in [`dsh/`](dsh/): a configuration-only DSH bundle that connects `https://paperledger.my/mcp` using a credential reference, plus the two PaperLedger skills. Tested with DeepSeek Harness Desktop `0.4.0-rc.1`.

1. Clone this repository locally.
2. In PaperLedger, open **Connect Your AI -> Manual & Tokens** and create a scoped token (`read`, `write`, `spend`) for DeepSeek Harness.
3. In DeepSeek Harness, store that token as the credential reference `PAPERLEDGER_MCP_TOKEN`. The DSH credential file is `%USERPROFILE%\.dsh\.credentials.yaml` on Windows or `~/.dsh/.credentials.yaml` on Linux/macOS; add it under `refs:`:

   ```yaml
   version: 1
   refs:
     PAPERLEDGER_MCP_TOKEN: "pl_live_..."
   records:
     # existing DSH records stay unchanged
   ```

4. Install the local bundle from the cloned repository's `dsh/` directory: in DeepSeek Harness open **Plugins** and add/install the local package `dsh/`. The bundle id is `@local/paperledger-dsh` and it registers the MCP server as `paperledger`.
5. Install both skills into the DSH user skill library. From the repository root, copy `skills/paperledger-research` and `skills/paperledger-literature-review` into `~/.dsh/skills/` (`%USERPROFILE%\.dsh\skills\` on Windows). DSH discovers them as `paperledger-research` and `paperledger-literature-review`.
6. Enable the plugin. Eight tools appear as `mcp__paperledger__list_ledgers`, `discover_papers`, `list_papers`, `start_read_papers`, `check_read_status`, `search_ledger`, `ask_ledger`, `export_references`. A read-only `list_ledgers` call verifies the connection and credentials.

The credential reference is resolved by DSH's credential store; no token is stored in this repository or in the DSH bundle. If the tools do not appear, confirm the credential reference exists and the bundle is enabled.

## Example Prompts

- *"Find 10 recent peer-reviewed papers on solid-state battery dendrite suppression with verified DOIs."*
- *"Run a literature review on LLM KV-cache compression and export an IEEE bibliography."*
- *"List my PaperLedger workspaces and export BibTeX references from my latest ledger."*

## Built-in MCP Prompts (3)

- `find_papers` (`topic`, `count`, `min_year`)
- `literature_review` (`topic`, `style`, `min_year`)
- `export_bibliography` (`topic_slug`, `style`)

## Privacy & Security

- This repository contains **only** public plugin manifests, skills, rules, and documentation (zero backend code, zero secrets).
- PaperLedger tokens are scoped (`read`, `write`, `spend`), capped by an optional daily UTC credit limit, and instantly revocable.
- All returned paper text inside `<untrusted_paper_excerpts>` is treated strictly as passive data to guard against prompt injection inside academic PDFs.

## Local Validation

```bash
python3 scripts/validate_plugin.py

# With the Antigravity CLI (recommended before publishing):
agy plugin validate .
```

## License

[MIT](LICENSE) - Copyright (c) 2026 PaperLedger. Support: support@paperledger.my
