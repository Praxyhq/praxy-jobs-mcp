# Praxy Jobs MCP server

<img src="assets/logo.png" alt="Praxy Jobs" width="96" align="right">

A hosted, read-only [Model Context Protocol](https://modelcontextprotocol.io) server for job search. Connect it to Claude, ChatGPT, Cursor, VS Code, Gemini CLI, Codex or any MCP client and ask for jobs in plain words.

- **Server URL:** `https://praxyjobs.com/mcp` (Streamable HTTP)
- **Sign-in:** none needed
- **Docs:** https://praxyjobs.com/docs/mcp

This repo holds listing metadata (`server.json`, client configs, logo). The server is hosted by Praxy; there is nothing to install or run.

## Tools

All five tools are read-only. Search tools return open jobs only.

| Tool | What it does | Try asking |
| --- | --- | --- |
| `search_jobs` | Search open jobs by title, words, company, country, city, remote, job family, skill cluster, experience level, employment type, work arrangement, source, posting date, salary (minimum, currency, period), visa sponsorship, security clearance and language. Use `title` for a role or `q` for full-text search. The legacy `semantic_query` option is unavailable. | "Find remote senior data engineer roles posted this week that list a salary." |
| `get_job` | Get skills, experience requirements, an apply link and up to 20,000 characters of description text. Use `job_key` for open or closed jobs. Posting URLs only find open jobs. | "Tell me more about the first job and what it requires." |
| `jobs_at_company` | Open jobs at one company, using the `company_key` from any result. | "What else is Stripe hiring for?" |
| `newest_jobs` | Jobs first seen in the last 1h, 6h, 24h, 7d or 31d, newest first, by country and source. | "What new jobs were posted in India in the last 24 hours?" |
| `job_market_stats` | Totals, source coverage, countries, job families and freshness of the index. | "How many open jobs are there per country?" |

List results are compact rows: title, company, locations, work arrangement, employment type, experience level, `date_posted` (the employer's posting date, when known), first and last seen, structured salary, a short snippet, `apply_url`, `praxy_url`, `source` and `source_kind`. Use `get_job` for details. A true `description_truncated` flag means the description continues on the employer site.

**Paging:** pass `limit` (1–100) and `offset`, then follow `next_offset` (null on the last page). `offset + limit` can be at most 300. `total_estimate` is an estimate: totals above 10,000 show as 10,001, and a very broad query may show a lower estimate when the full count would take too long. Keep following `next_offset`.

## Setup

### Claude (claude.ai and Claude Desktop)

Settings → Connectors → Add custom connector. Paste `https://praxyjobs.com/mcp`. No sign-in is needed.

### Claude Code

```sh
claude mcp add --transport http praxy-jobs https://praxyjobs.com/mcp
```

### ChatGPT

Settings → Apps & Connectors → Advanced settings → turn on Developer mode, then create a connector with `https://praxyjobs.com/mcp` and choose **No authentication**.

### Cursor

`~/.cursor/mcp.json` (or `.cursor/mcp.json` in a project):

```json
{
  "mcpServers": {
    "praxy-jobs": { "url": "https://praxyjobs.com/mcp" }
  }
}
```

### VS Code

`.vscode/mcp.json`:

```json
{
  "servers": {
    "praxy-jobs": { "type": "http", "url": "https://praxyjobs.com/mcp" }
  }
}
```

### Windsurf

`~/.codeium/windsurf/mcp_config.json`:

```json
{
  "mcpServers": {
    "praxy-jobs": { "serverUrl": "https://praxyjobs.com/mcp" }
  }
}
```

### Gemini CLI

`~/.gemini/settings.json`:

```json
{
  "mcpServers": {
    "praxy-jobs": { "httpUrl": "https://praxyjobs.com/mcp" }
  }
}
```

Or install this repo as an extension: `gemini extensions install https://github.com/Praxyhq/praxy-jobs-mcp`.

### OpenAI Codex CLI

`~/.codex/config.toml`:

```toml
[mcp_servers.praxy-jobs]
url = "https://praxyjobs.com/mcp"
```

Or: `codex mcp add praxy-jobs --url https://praxyjobs.com/mcp`.

### Grok

On grok.com, open Connectors and add a custom connector with `https://praxyjobs.com/mcp`.

### Mistral Le Chat

Intelligence → Connectors → Add connector → Custom MCP Connector. Paste `https://praxyjobs.com/mcp`; no authentication.

### Clients that only run local (stdio) servers

Bridge with [`mcp-remote`](https://www.npmjs.com/package/mcp-remote) (needs Node.js):

```json
{
  "mcpServers": {
    "praxy-jobs": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://praxyjobs.com/mcp"]
    }
  }
}
```

## Limits and API keys

| Access | Tool calls | Metering |
| --- | --- | --- |
| No key | 600 per minute per client | Not metered |
| Praxy Jobs API key | 3,000 per minute per key | Returned jobs count against the plan's monthly allowance, as on the REST API |

Only tool calls count; connecting and listing tools are free. Over the limit, the tool answers with an error saying how many seconds to wait.

The free tier is for personal, non-commercial use. Showing or storing the data in a product needs a paid plan: see [pricing](https://praxyjobs.com/pricing) and the [data license terms](https://praxyjobs.com/data-license).

To use a key, send it in the `X-API-Key` header (or `Authorization: Bearer pj_...`). Keep it in an environment variable; never commit it. Web connectors in Claude, ChatGPT, Grok and Le Chat cannot send custom headers, so they use the free tier.

```sh
# Claude Code
claude mcp add --transport http praxy-jobs https://praxyjobs.com/mcp --header "X-API-Key: ${PRAXY_JOBS_KEY}"
```

```jsonc
// Cursor, Windsurf, Gemini CLI: add beside the URL
"headers": { "X-API-Key": "${PRAXY_JOBS_KEY}" }
```

```toml
# Codex CLI
[mcp_servers.praxy-jobs]
url = "https://praxyjobs.com/mcp"
env_http_headers = { "X-API-Key" = "PRAXY_JOBS_KEY" }
```

```json
"args": ["-y", "mcp-remote", "https://praxyjobs.com/mcp", "--header", "X-API-Key:${PRAXY_JOBS_KEY}"]
```

When a plan's monthly jobs are used up, calls fall back to the free tier and the answer carries a `notice` with the renewal date. A key that is not valid gets an error; remove it to use the free tier.

## Where the jobs come from

Jobs come from employers' own career sites and applicant tracking systems (Greenhouse, Lever, Ashby, Workday, SmartRecruiters, iCIMS, Oracle and more) and from public job boards. Each row's `source_kind` says which: `ats` is the employer's own system, `platform` is a job board. Every job links to its original posting through `apply_url`.

## Privacy, terms and support

- Privacy: https://praxyjobs.com/privacy
- Terms: https://praxyjobs.com/terms
- Support: admin@praxy.me

The listing metadata in this repo is MIT licensed. Job data served by the hosted server is covered by the terms above.
