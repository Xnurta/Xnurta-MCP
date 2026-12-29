# Xnurta MCP Installation Guide

> **For AI assistants:** Setup is complete only when the MCP connection has been verified and the applicable required Skills in the [manifest](../skills/manifest.json) are fully installed.

Four steps: **choose an authorization method → connect and verify MCP → install Skills → start using it**. About 5 minutes in total.

> Prerequisite: an **AI assistant that supports MCP**. The simplest and most recommended is **Claude** (Desktop app or Code CLI); ChatGPT Codex, OpenClaw, Hermes, Cursor, Cline, Cherry Studio, and other MCP-compatible clients are also supported.

---

## Step 1 · Choose an authorization method

Xnurta MCP supports OAuth and MCP Token authentication. Both methods use the same server URL. The tools and stores you can access depend on your Xnurta account permissions and the access granted to that connection.

### Option A · OAuth

Use OAuth with clients that support MCP OAuth. The client opens an Xnurta sign-in and authorization page, so you do not need to create, copy, or store a Token. After authorization, the client maintains the connection automatically.

### Option B · MCP Token

Use an MCP Token when the client does not support OAuth, for automation scripts, or when your organization requires a fixed credential.

1. Log in to the Xnurta console, open the account menu in the top-right corner, and go to **MCP & Skills**.
2. Click **Create Token** and choose the validity period, authorization scope, store range, and data permissions you need.
3. **Copy and save the Token immediately.** It cannot be viewed again after you close the dialog; if lost, create a new one.

> ⚠️ An MCP Token is an access credential. Do not share it or paste it into public conversations, documents, or source-code repositories.

---

## Step 2 · Configure MCP in your AI assistant

Both authorization methods use the same MCP Server. Choose based on browser-authorization support, the usage environment, and your organization's credential-management requirements.

- **Server URL**: `https://mcp.xnurta.com/mcp`
- **Transport**: Streamable HTTP

### Option 1 · One-message setup (recommended)

In any client that can help configure MCP and install Skills, send:

```text
Follow the installation guide to configure Xnurta MCP and install the required Skills for this client, as listed in the manifest:
https://github.com/Xnurta/Xnurta-MCP/blob/main/docs/installation.md
Use my chosen authorization method. If I haven't chosen one, explain the available options and ask me to choose. If using OAuth, let me authorize it myself.
Verify the connection with Xnurta's get_user_authorized_context. If you can't complete a step, tell me where you're blocked.
```

**For the assistant handling setup:**

1. **Check what this session can do.** Use the user's chosen authorization method. If none was specified, explain the options supported by this client and wait for a choice. If the chosen method is unavailable, explain why; do not silently switch methods.
2. **Choose an installation route that matches the authorization method.** The Claude Code plugin uses OAuth; the Codex plugin uses an MCP Token from `XNURTA_TOKEN`. If the plugin is incompatible with the chosen method or the session cannot install it, check whether you can configure MCP through the client's settings, configuration file, or supported commands. If neither route can be completed in this session, tell the user exactly which step they need to do.
3. **Let the user authorize OAuth.** Use the client's built-in flow. Follow the [OAuth request checks](#oauth) when constructing or inspecting requests. Tell the user before opening the sign-in page, then have them sign in, review the requested access, and approve it themselves.
4. **Verify the connection and the Skills separately.** Call [`get_user_authorized_context`](#verify-the-connection) on the Xnurta connection and check the authorized stores. Confirm that the [required Skills](#step-3--install-skills) are fully installed without reinstalling copies already provided by the plugin. If a new session is needed to load the tools, say what's done and what still needs verification.

### Option 2 · Plugin installation

#### Desktop apps

> In regular Claude Desktop or Claude on the web, use the [Custom Connector](#claude-desktop--claude-claudeai-custom-connector-no-configuration-files) below for Chat. A Custom Connector provides MCP Tools only; add Skills separately under **Settings → Skills**. The marketplace flow below applies only to Claude Code Desktop.

##### Claude Code Desktop

1. Switch to the **Code** tab.
2. Select **+ → Plugins → Add plugin** next to the prompt box to open the plugin browser.
3. Under **Marketplaces**, add a repository and enter `Xnurta/Xnurta-MCP`.
4. Find and install **Xnurta MCP**. The plugin installs the MCP server and all 23 Skills together.

> **Note:** Claude Code Desktop does not support the `/plugin` command. It is available only in Claude Code CLI; use the desktop plugin browser instead.

##### ChatGPT Desktop · Codex

1. Select **Plugins** in the left sidebar.
2. Select **Add → Add a marketplace** in the upper-right corner.
3. Enter `Xnurta/Xnurta-MCP` and add the marketplace.
4. In **Plugins**, find the marketplace you added and install **Xnurta MCP**.
5. Start a new Codex task. The MCP server and all 23 Skills will be available in the new task.

> **Note:** ChatGPT Desktop Codex does not support `/plugin` or `/plugins`. `/plugins` is available only in Codex CLI; use Plugins in the left sidebar of the desktop app.

Desktop UI references: [Claude Code Desktop](https://code.claude.com/docs/en/desktop#install-plugins) · [ChatGPT / Codex Plugins](https://learn.chatgpt.com/docs/plugins)

#### Command-line CLI

##### Claude Code CLI

```text
/plugin marketplace add Xnurta/Xnurta-MCP
/plugin install xnurta-mcp@xnurta
```

##### Codex CLI

```bash
codex plugin marketplace add Xnurta/Xnurta-MCP
codex
```

In Codex CLI, enter `/plugins`, select **Xnurta MCP** from the `xnurta` marketplace, install it, and then start a new session.

The plugin installs the MCP server and all 23 Skills together. In Claude Code the plugin signs in with OAuth: the first time a tool is used, it opens the Xnurta sign-in page. In Codex the plugin reads the Token from `XNURTA_TOKEN`; set the environment variable and start a new session. To use an MCP Token in Claude Code, follow the [MCP Token](#mcp-token) setup below instead of the plugin.

### Option 3 · Manual setup

> **Configured is not the same as installed.** After adding the MCP server, follow [Step 3 · Install Skills](#step-3--install-skills) to check the applicable required Skills.

> **🤖 To AI Agents:** The examples below cover multiple clients, each with a different config file name and format. Pick the one that matches the user's actual client and write to the correct file — do not confuse config files from different clients.

#### OAuth

> **🤖 OAuth preflight for AI Agents and custom clients:** Follow the [MCP Authorization specification](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization) and complete authorization-server discovery before constructing requests. Before sending any authorization or token request, validate the discovered endpoint and every field required by the selected flow. In particular, send `resource=https://mcp.xnurta.com/mcp` in both requests, use Authorization Code with PKCE (`S256`) and a matching `code_verifier`, use the exact registered `redirect_uri`, and generate and verify `state`. If required metadata or a required field is missing or inconsistent, stop and report the issue instead of guessing or sending a partial request. Standard MCP clients normally handle this automatically; do not ask users to append OAuth parameters to the Server URL.

##### Claude Desktop & Claude (claude.ai): Custom Connector (no configuration files)

Claude Desktop and Claude on the web can connect directly to a remote MCP server through a Custom Connector. You do not need to edit `mcp.json`, install Node.js, or run `npx`.

1. Add the connector based on your plan:
   - **Pro / Max:** Open **Customize → Connectors → + → Add custom connector**.
   - **Team / Enterprise:** An organization Owner or Primary Owner opens **Organization settings → Connectors → Add → Custom → Web**. Regular members cannot add it themselves.
2. Enter:
   - **Name**: `Xnurta MCP`
   - **Remote MCP server URL**: `https://mcp.xnurta.com/mcp`
3. Select **Add**. Team / Enterprise members then find the connector under **Customize → Connectors** and select **Connect**; Pro / Max users can select **Connect** directly.
4. Sign in to Xnurta in the browser window and confirm your individual authorization.
5. Return to Claude. When the connector shows **Connected**, the MCP Tools are available immediately; no restart is required.

##### Claude Code CLI / the Code tab in Claude Desktop

```bash
claude mcp add --transport http xnurta-mcp https://mcp.xnurta.com/mcp
```

After adding the server, enter `/mcp`, select `xnurta-mcp`, and follow the prompt to authorize in your browser.

##### ChatGPT Codex

For OAuth, configure the MCP server manually rather than using the Token-based Codex plugin. Add or update this entry in `~/.codex/config.toml` without changing unrelated settings. Do not configure a Bearer Token on this OAuth entry:

```toml
[mcp_servers.xnurta-mcp]
url = "https://mcp.xnurta.com/mcp"
```

Keep configuration separate from authorization: some versions of `codex mcp add` can start OAuth immediately. Use the OAuth flow for the Codex client you are setting up. If its CLI supports `--no-browser`, generate and check the link before opening it:

```bash
codex mcp login xnurta-mcp --no-browser
```

Do not assume the desktop app and a separate CLI share configuration or login state. Check that the generated URL meets the OAuth requirements above and contains exactly one `resource` set to `https://mcp.xnurta.com/mcp`. Do not open or rewrite an invalid link. Once it passes, keep the same login process running while the user authorizes, then verify the connection in Codex.

##### Other MCP clients that support OAuth

Add a remote or Streamable HTTP MCP server with this URL:

```text
https://mcp.xnurta.com/mcp
```

Select **OAuth**, **Sign in**, or **Authenticate**, depending on the wording used by your client, and complete authorization in your browser.

> **OAuth compatibility:** The client must include `resource` in both the authorization request and token request, using the complete MCP Server URL: `https://mcp.xnurta.com/mcp`. Compliant MCP OAuth clients handle this automatically; users do not need to configure it or append `resource` to the Server URL. Custom clients and manual DCR + PKCE implementations must support it explicitly and follow the preflight requirements above.

#### MCP Token

##### Claude Code CLI / the Code tab in Claude Desktop

```bash
claude mcp add --transport http xnurta-mcp https://mcp.xnurta.com/mcp --header "Authorization: Bearer <YOUR_TOKEN>"
```

Keep the default **local scope** (current project folder only) so the token doesn't leak into other projects.

##### Claude Desktop (Chat, when the UI has no Bearer option)

Edit `claude_desktop_config.json` (Windows: `%APPDATA%\Claude\`; macOS: `~/Library/Application Support/Claude/`), wrap the server with `mcp-remote`, then restart:

```json
{
  "mcpServers": {
    "xnurta-mcp": {
      "command": "npx",
      "args": ["mcp-remote", "https://mcp.xnurta.com/mcp", "--header", "Authorization: Bearer ${XNURTA_TOKEN}"],
      "env": { "XNURTA_TOKEN": "<your token>" }
    }
  }
}
```

##### ChatGPT Codex (`~/.codex/config.toml`)

```toml
[mcp_servers.xnurta-mcp]
url = "https://mcp.xnurta.com/mcp"
bearer_token_env_var = "XNURTA_TOKEN"
http_headers = {}
```

##### OpenClaw

```bash
openclaw mcp add xnurta-mcp \
  --url https://mcp.xnurta.com/mcp \
  --transport streamable-http \
  --header "Authorization: Bearer $XNURTA_TOKEN"
```

> ⚠️ Older versions of OpenClaw have a bug where streamable-http does not forward custom Authorization headers (fixed since roughly late April 2026). If you get a 401, upgrade to the latest version first.

##### Hermes (`~/.hermes/config.yaml`)

```yaml
mcp_servers:
  xnurta-mcp:
    url: "https://mcp.xnurta.com/mcp"
    headers:
      Authorization: "Bearer ${XNURTA_TOKEN}"
```

Then run `/reload-mcp` inside Hermes.

##### Other MCP clients (Cursor, Cline, Cherry Studio, etc.)

Add a remote / Streamable HTTP server in the client's MCP settings with the URL above and an `Authorization: Bearer <YOUR_TOKEN>` header.

### Environment variable setup (`XNURTA_TOKEN`)

This environment variable is required only when you use an MCP Token. Codex, Hermes, and other clients can read the Token from `XNURTA_TOKEN` so the credential does not need to be written directly in a configuration file.

#### macOS / Linux

For the current terminal session:

```bash
export XNURTA_TOKEN=<your-token>
```

To persist it, add the export to your shell profile such as `~/.zshrc` or `~/.bashrc`.

#### Windows

For the current PowerShell session:

```powershell
$env:XNURTA_TOKEN = "<your-token>"
```

To persist it for your user account:

```powershell
[System.Environment]::SetEnvironmentVariable("XNURTA_TOKEN", "<your-token>", "User")
```

Restart Claude Code or Codex after setting a persistent environment variable. Never commit the token or paste it into a marketplace manifest.

### Verify the connection

After configuring OAuth or an MCP Token, call `get_user_authorized_context` on the **Xnurta MCP** connection. A saved configuration or an installed plugin does not verify the connection. If the tools are not loaded in this session, reload or open a new session as required by the client, then verify:

| Result | Meaning |
|--------|---------|
| Returns your userId and authorized stores | Connection verified; check that the expected stores are present |
| Returns an empty list of authorized stores | The connection responded, but no usable stores were verified; check the granted store access |
| Client prompts you to sign in or authorize | OAuth is not complete; open the page and finish authorization |
| Returns 401 | Credentials are missing or invalid; check the OAuth connection or MCP Token |
| Returns 403 | Access was denied; check the error for a missing permission or an account, store, or feature restriction |
| Timeout | Check your network |

---

## Step 3 · Install Skills

Skills live in this repo's [`skills/`](../skills/) directory, in two tiers:

If you are searching in Xnurta Skill Hub, use the **Xnurta Skill Hub official name** in the [README tables](../README.md#skills). The `xnurta-*` IDs below identify the same Skills for GitHub installation.

> **For AI assistants:** Read [`skills/manifest.json`](../skills/manifest.json) before installing or updating. Install applicable entries marked `required: true`; if the manifest groups Skills by `toolFamily`, install the required entries for the families the user needs. Do not reinstall complete copies, and install optional Skills only with the user's approval. Compare local `metadata.version` with the manifest and flag outdated versions. An unreadable file or a matching version alone does not prove the install is complete. Do not repeat this check during normal queries.

Install from a checkout or ZIP and copy the **entire Skill directory recursively**. Do not fetch just `SKILL.md`. Verify that the installed version contains every file from the selected source directory, including nested `references/` and, for any Skill that ships them, `scripts/`. For these MCP-only Skills, explicitly check `xnurta-sqp-insight/references/data-sources.md` and `xnurta-category-scorecard/references/data-contract.md`. Replace the installed directory as a unit on upgrade so old scripts and instructions do not remain active. If any required file is missing, report an incomplete installation and reinstall the complete directory; a successful MCP connection is not successful Skill installation.

Required and optional are scoped to each **tool family**: install the Required Skills of the families you use.

#### Sponsored Ads

**Required (8)** — covering core queries, managed-group management, SP campaign creation, and ad editing:

- `xnurta-query-ads-performance` — ad performance queries
- `xnurta-query-entity-metadata` — entity configuration queries
- `xnurta-query-operation-log` — operation log queries
- `xnurta-create-ai-group` — create AI managed groups
- `xnurta-edit-ai-group` — edit one or multiple AI managed groups
- `xnurta-delete-ai-group` — delete AI managed groups
- `xnurta-edit-ads` — edit supported live campaign, keyword, target, promoted-product, and negative-targeting settings
- `xnurta-create-campaign` — create SP, SB, or SD campaigns with ad groups, advertised products, targeting, negative targeting, placements, and optional AMC audiences; add ad groups to existing campaigns of any type; create portfolios

**Optional tool Skills (4)** — extra MCP tools, each behind its own permission; add the ones the account is licensed for:

- `xnurta-manage-keyword-list` — keyword lists that campaigns, ad groups and managed groups reference by id (`amazon_sa_keywords_list:write`)
- `xnurta-manage-sa-labels` — labels on campaigns, keywords and ASINs: search, create, edit, move, delete, attach and detach (`amazon_sa_label:write`)
- `xnurta-manage-product-lines` — product lines (the two-level tree on the Product Lines page): list, look up by ASIN, create, rename, move, delete, and add, remove, replace or clear a line's ASINs; writes run at once and cannot be undone (`amazon_sa_label:write`)
- `xnurta-query-market-data` — market search performance uses `sqp:read`, ABA rankings use `amazon_sa_performance_data:read`, brand peer benchmarks use `benchmark:read`, and Market Insight reports (share of voice and page rank) use `market_insight:read`. Each tool can be used independently when authorized.

**Optional (12)** — advanced analysis and operational playbooks; add as needed after the required ones (under [`skills/`](../skills/)):

- `xnurta-weekly-ads-report` — weekly ads report
- `xnurta-monthly-ads-report` — monthly ads report
- `xnurta-ads-structure-analysis` — ad structure analysis
- `xnurta-product-diagnosis` — product diagnosis
- `xnurta-asin-deep-dive` — single-ASIN deep dive
- `xnurta-search-term-diagnosis` — search-term diagnosis
- `xnurta-sqp-insight` — SQP / ABA diagnosis for selected terms or ASINs
- `xnurta-category-scorecard` — category performance against matched brand peer ranges
- `xnurta-promo-prep` — promotion preparation
- `xnurta-promo-monitor` — promotion monitoring on event days
- `xnurta-promo-reset` — post-promotion configuration reset
- `xnurta-ai-managed-audit` — AI managed-group diagnosis against a configurable success standard

#### Amazon DSP

**Required (1)** — install it when you use the DSP tools (each DSP tool needs its own permission, separate from Sponsored Ads - `get_dsp_perf` needs `amazon_dsp_performance_data:read`, `get_dsp_entity_metadata` needs `amazon_dsp_ads_configuration:read` and `get_dsp_operation_log` needs `amazon_dsp_ads_logs:read`):

- `xnurta-query-dsp` — read DSP advertisers, orders, line items, creatives, audiences, products, supply sources, placements and deals: configuration, performance and change history

Pick the installation route that matches your assistant:

- **Agents that can act on their own** (Claude Code, ChatGPT Codex, Cursor, etc.): point the AI at the skill directories and say "install the required Skills" for the families you use (8 for Sponsored Ads, 1 for Amazon DSP); add optional Skills as needed.
- **Chat / UI-based assistants** (Claude web or desktop app, etc.): add them manually in each client's settings (in Claude, for example: Settings → Skills → upload, one by one).

---

## Step 4 · Start querying

Four moves: 1) ask the assistant to list your authorized stores → 2) pick a store → 3) ask in natural language → 4) take the results (export tables / charts / drop into a report).

**Example prompts:**

- Performance:
  - "Top 10 campaigns by spend last week, with ACOS."
  - "This product line's TACOS trend over the past 8 weeks."
  - "The 5 campaigns with the biggest ACOS increase this week vs last week."
- Configuration:
  - "List all enabled SP campaigns with their daily budgets."
  - "This ASIN's inventory, title, and ad-type eligibility."
- Operation logs:
  - "AI automatic bid adjustments in the past 7 days."
  - "Who changed this campaign's budget, and when?"

**Going further**: have the assistant combine multiple queries into a weekly report, export CSV/Excel, or calculate true profit against your costs/goals; turn frequent prompts into reusable templates.

---

## FAQ

**Q: Getting 401 Unauthorized?**
Check that your client is sending valid credentials. For OAuth, check whether the connection has expired or been revoked. For an MCP Token, check that it is configured correctly, complete, active, and unexpired. If you are using an older OpenClaw version, update the client first.

**Q: Getting 403 Forbidden?**
Read the error message. If it identifies a missing scope, grant that scope to the OAuth connection or MCP Token. If your account cannot access the store or feature, check your Xnurta account permissions; signing in again will not expand them.

**Q: How far back can I query?**
Ad performance and operation-log queries can start up to 15 months back. Each daily performance or operation-log request can span up to 90 calendar days, inclusive; split longer ranges into multiple requests. Campaign-level hourly (AMS) performance is available for SP, SB, and SD. Hourly keyword-by-placement performance is SP-only. Both hourly views are capped at 7 calendar days per request.

**Q: Is the data real-time?**
It follows the Xnurta platform's update cadence — not second-level real-time.

**Q: Which stores can I query?**
The available stores depend on your Xnurta account permissions and the scope granted through OAuth or the MCP Token. The final visible scope never exceeds your account permissions.

**Q: Which write operations are supported?**
Xnurta MCP supports creating, editing, and deleting AI managed groups; creating SP, SB, or SD campaigns and portfolios; managing keyword lists, labels and product lines; and editing campaign budgets, status, SP bidding strategies, placement adjustments, and AMC audience bid adjustments. It also supports keyword and target status and bids, promoted products, and supported negative targeting. Writes directly modify live configuration and take effect immediately, so verify the profile and object, confirm the exact change where required, and read back the result. Using a separate campaign-delete operation is not supported; archiving through a campaign status update is supported.

**Q: Which managed-group settings can I manage through MCP?**
When creating or editing an SP/SB managed group, you can reference existing keyword lists by ID for brand terms, competitor terms, target-harvest exclusions, and negative-targeting exclusions. The list-type fields for the two exclusions are read-only.

Managed-group schedules can be read and written for SP/SB only; there is no SD schedule tool. Existing templates can be read and applied, but reusable template definitions can only be created or edited in the platform. You can read RBA rule conditions, actions, periods, and hourly matrices, but cannot edit rule configuration through MCP. Action space can switch from RBA to AI, but not from AI to RBA.
