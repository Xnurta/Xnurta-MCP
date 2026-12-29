# Xnurta MCP

Bring Xnurta's advertising capabilities into your own AI agent (Claude, ChatGPT, and more) and make your data part of your workflow — query data, run analyses, and calculate true profitability in plain language, combining your own costs, margins, and goals. After authorization, there is no need to repeatedly sign in to the platform, export spreadsheets, or switch between systems.

Xnurta MCP supports data queries, AI managed-group management, SP/SB/SD campaign and ad group creation, portfolio creation, keyword-list, label and product-line management, and live Amazon Sponsored Ads editing. You can create SP, SB, or SD campaigns with ad groups, advertised products, targeting, and placement settings, or add new ad groups to an existing campaign of any type, and create portfolios; update campaign budgets, status, and SP bidding strategies; change portfolio membership, portfolio budgets and flight dates, and ad group state; and manage keywords, targets, promoted products, and negative targeting. Using a separate campaign-delete operation is not supported; archiving a campaign through a status update is supported.

Xnurta MCP also reads **Amazon DSP** (read-only): advertisers, orders, line items, creatives, audiences, products, supply sources, placements and deals - their current configuration, performance over a date range, and change history. DSP access is separate from Sponsored Ads, with one permission per DSP tool.

---

## What Xnurta MCP can do for you

- **Query your data in natural language** — ask "rank last week's campaigns by ACOS" or "show this product line's TACOS trend over the past 8 weeks" right inside your AI assistant. After authorization, there is no need to repeatedly sign in or export data.
- **Calculate true profitability with your own data** — hand your costs / margins / goals to the AI and let it pull ad spend: "based on real margins, which campaigns are losing money — cut or scale?" Questions that require combining ad data with your own business data are exactly what the platform alone can't answer.
- **Codify your own playbook** — save frequent questions as templates, or even schedule a weekly report routine that runs every Monday.
- **Manage AI managed groups** — create, edit, or delete managed groups after explicit confirmation, then read back the resulting state.
- **Create SP, SB, or SD campaigns** — create campaigns of any supported type with ad groups, advertised products, automatic, keyword, or product targeting, negative targeting, and placement settings, and create portfolios, after reviewing the complete structure.
- **Edit live ad entities** — update campaign budgets, status, SP bidding strategies, placement adjustments, and AMC audience bid adjustments; adjust keyword or target bids; and manage promoted products or negative targeting. Writes take effect on the live account, so the assistant must confirm the target and exact change first.
- **Diagnose search terms** — classify search terms with reproducible rules, identify wasted spend, negative and harvest candidates, and fragmented exact-keyword coverage using thresholds derived from order value and target ACOS.
- **Reset promotion changes safely** — recover human bid, budget, placement, and managed-group changes made for a promotion, then restore all changes or stage the reset by post-promotion performance with preview and read-back.

### What you can query and manage

| Category | Contents |
|----------|----------|
| **Performance / report data** | Impressions, clicks, spend, sales, ACOS, ROAS, CTR, CVR, CPC, and more; AI-managed metrics; business metrics such as total sales, TACOS, sessions, and Buy Box share |
| **Entity configuration / metadata** | Campaigns, ad groups, targets, advertised products, ASINs, managed groups, product lines |
| **Operation logs** | Human and AI action history, filterable by operator, action type, entity, and time window |
| **AI managed-group management** | Create, edit, and delete SP, SB, and SD managed groups; update supported optimization targets, budgets, campaign membership, and AI action-space settings |
| **Amazon DSP (read-only)** | Advertisers, orders (DSP campaigns), line items, creatives, audiences, products, supply sources, placements and deals: configuration, performance and change history. Each DSP tool needs its own permission; DSP figures are reported beside Sponsored Ads, never combined with them |
| **Ad entity management** | Create SP, SB, or SD campaigns and portfolios; update campaign budgets, status, SP bidding strategies, placement adjustments, and AMC audience bid adjustments; manage keyword and target status and bids; archive promoted products; create, copy, or update supported negative targeting |

---

## Supported AI assistants

Xnurta MCP works with any MCP-compatible AI assistant. Recommended and fully tested:

| AI assistant | Recommendation |
|--------------|----------------|
| **Claude Code** | ⭐ Recommended |
| **ChatGPT** | ⭐ Recommended |

Other MCP-compatible clients — Cursor, Cline, Claude Desktop, OpenClaw, Hermes, Cherry Studio, and more — work with the standard configuration in the [Installation Guide](docs/installation.md).

---

## Quick start (4 steps)

1. **Choose an authorization method and connect MCP** — Xnurta MCP supports both OAuth and MCP Token; choose based on client capabilities and usage requirements.
2. **Verify the connection** — call `get_user_authorized_context` and confirm the authorized store scope.
3. **Install Skills** — from this repo's [`skills/`](skills/) directory.
4. **Start querying** — ask in natural language.

### Plugin installation (Claude Code / Codex)

Add the marketplace, then install the plugin. Desktop app users should use the Plugins settings; command-line users can use the CLI commands. See [Plugin installation](#plugin-installation) below or **[Installation Guide · Option 2](docs/installation.md#option-2--plugin-installation)**.

### One-message setup (recommended)

In any client that can help configure MCP and install Skills, send:

```text
Follow the installation guide to configure Xnurta MCP and install the required Skills for this client, as listed in the manifest:
https://github.com/Xnurta/Xnurta-MCP/blob/main/docs/installation.md
Use my chosen authorization method. If I haven't chosen one, explain the available options and ask me to choose. If using OAuth, let me authorize it myself.
Verify the connection with Xnurta's get_user_authorized_context. If you can't complete a step, tell me where you're blocked.
```

See the [Installation Guide](docs/installation.md#option-1--one-message-setup-recommended) for choosing an installation route, verifying the connection, and checking that the required Skills are installed.

---

## Skills

MCP Tools determine *what data the AI can get*; Skills determine *how well the AI uses it*. Each Skill belongs to a **tool family** - Sponsored Ads or Amazon DSP - and **Required / Optional is scoped to that family**: install the Required Skills of the families you actually use.

Use the **Xnurta Skill Hub official name** to find a Skill in the Hub, and the **GitHub Skill ID** to install it from this repository.

### Sponsored Ads

**Required (8)** — core query, managed-group management, SP campaign creation, and ad-editing capabilities:

| Xnurta Skill Hub official name | GitHub Skill ID | MCP Tool | Purpose |
|-------------------------------|-------|----------|---------|
| Amazon Ads Performance Query Tool | [xnurta-query-ads-performance](skills/xnurta-query-ads-performance/) | `get_ads_perf` | Query ad performance metrics: spend, ACOS, ROAS, trends, rankings, period comparison, plus hourly (AMS) and keyword × placement views |
| Amazon Ads Configuration Query Tool | [xnurta-query-entity-metadata](skills/xnurta-query-entity-metadata/) | `get_entity_metadata` | Query entity configuration: campaign / ad group / target / ASIN / managed group names, status, settings, plus managed-group schedules, enabled campaign automation-rule types, and rule-mode rule configuration |
| Amazon Ads Operation Log Query | [xnurta-query-operation-log](skills/xnurta-query-operation-log/) | `get_operation_log` | Query operation logs: human and AI bid, budget, and status changes |
| Create AI Managed Group | [xnurta-create-ai-group](skills/xnurta-create-ai-group/) | `create_sd_ai_managed_group` / `save_sp_sb_ai_managed_group` / `save_sp_sb_ai_group_schedule` / `get_ai_group_template` | Create SP, SB, or SD AI managed groups, optionally from a platform template and with an SP/SB schedule |
| Edit AI Managed Group | [xnurta-edit-ai-group](skills/xnurta-edit-ai-group/) | `edit_sd_ai_managed_group` / `save_sp_sb_ai_managed_group` / `save_sp_sb_ai_group_schedule` / `get_ai_group_template` | Edit one or multiple AI managed groups, apply templates, manage SP/SB schedules |
| Delete AI Managed Group | [xnurta-delete-ai-group](skills/xnurta-delete-ai-group/) | `delete_ai_managed_group` | Delete a managed group and release or migrate its campaigns |
| Amazon SA Ads Edit Tool | [xnurta-edit-ads](skills/xnurta-edit-ads/) | `batch_update_ads` | Edit live campaign settings, keyword and target bids/status, promoted products, and negative targeting; protected operations require explicit two-phase confirmation |
| Amazon SA Campaign Creation | [xnurta-create-campaign](skills/xnurta-create-campaign/) | `create_sp_sb_campaign` / `create_sd_campaign` / `create_sp_ad_group` / `create_sb_ad_group` / `create_sd_ad_group` / `create_portfolio` | Create SP, SB, or SD campaigns with ad groups, advertised products, automatic/keyword/product targeting, negative targeting, placements, and optional AMC audiences; add ad groups to existing campaigns of any type; create portfolios |

**Optional tool Skills (4)** — extra MCP tools, each behind its own permission; add the ones the account is licensed for:

| Xnurta Skill Hub official name | GitHub Skill ID | MCP Tool | Purpose |
|-------------------------------|-------|----------|---------|
| Amazon SA Keyword List Management | [xnurta-manage-keyword-list](skills/xnurta-manage-keyword-list/) | `get_keyword_list` / `create_keyword_list` / `update_keyword_list` / `delete_keyword_list` | Create, read, edit and delete keyword lists that campaigns, ad groups and managed groups reference by id |
| Amazon SA Label Management | [xnurta-manage-sa-labels](skills/xnurta-manage-sa-labels/) | `query_labels` / `query_label_resources` / `save_labels` / `delete_labels` / `manage_label_resources` | Manage labels on campaigns, keywords and ASINs: search and inspect, create manual / rule / automatic labels, edit, move, delete, and attach or detach resources. Needs the `amazon_sa_label:write` permission |
| Amazon SA Product Line Management | [xnurta-manage-product-lines](skills/xnurta-manage-product-lines/) | `query_product_lines` / `save_product_lines` / `delete_product_lines` / `manage_product_line_asins` | Manage product lines (the two-level tree on the Product Lines page): list lines with children, ASIN counts, creator and updater; list a line's ASINs; look up which lines hold given ASINs; create, rename, change shops and move lines; delete lines; add, remove, replace or clear a line's ASINs. Writes run at once and cannot be undone. Needs the `amazon_sa_label:write` permission |
| Market and Peer Data Query Tool | [xnurta-query-market-data](skills/xnurta-query-market-data/) | `get_market_search_perf` / `get_aba_search_term_rank` / `get_peer_benchmark` / `get_market_insight` | Permissions are per tool: market search performance uses `sqp:read`, ABA rankings use `amazon_sa_performance_data:read`, brand peer benchmarks use `benchmark:read`, and Market Insight reports (share of voice and page rank) use `market_insight:read`. Missing one scope does not block other authorized queries |

**Optional (12)** — advanced analysis and operational playbooks; add as needed once the required Skills are installed:

| Xnurta Skill Hub official name | GitHub Skill ID | Purpose |
|-------------------------------|-------|---------|
| Weekly Ads Report | [xnurta-weekly-ads-report](skills/xnurta-weekly-ads-report/) | Weekly ads report: KPI card with WoW comparison, 7-day trend, anomalies, top movers, next-week actions |
| Monthly Ads Report | [xnurta-monthly-ads-report](skills/xnurta-monthly-ads-report/) | Monthly ads report: full-month KPIs (MoM + YoY), structural breakdown, product and keyword analysis |
| Ads Structure Analysis | [xnurta-ads-structure-analysis](skills/xnurta-ads-structure-analysis/) | Structure analysis: locate structural mismatches across campaign type / marketplace / portfolio / weekday / hour-of-day dimensions and campaign-size tiers |
| Product Diagnosis | [xnurta-product-diagnosis](skills/xnurta-product-diagnosis/) | Product diagnosis: ASIN health tiering, variant comparison, keep/optimize/cut recommendations |
| Search Term Traffic Diagnosis | [xnurta-search-term-diagnosis](skills/xnurta-search-term-diagnosis/) | Search-term diagnosis: classify search terms and surface spend distribution, negative and harvest candidates, and fragmented exact keywords using store-specific thresholds |
| ASIN Deep Dive | [xnurta-asin-deep-dive](skills/xnurta-asin-deep-dive/) | ASIN deep dive: for one ASIN or parent ASIN, where the traffic comes from and how concentrated it is, how the advertising is built around it, which variant deserves the budget, stock risk, and what mechanism is driving ACOS - with every figure labelled by the evidence behind it |
| Category Scorecard | [xnurta-category-scorecard](skills/xnurta-category-scorecard/) | Performance and matched brand peer ranges for a specified category or confirmed ASIN set; MCP-only, read-only |
| SQP Insight | [xnurta-sqp-insight](skills/xnurta-sqp-insight/) | Targeted SQP and ABA diagnosis for selected terms or ASINs; MCP-only, read-only |
| Promo Prep | [xnurta-promo-prep](skills/xnurta-promo-prep/) | Promotion preparation: check readiness, size the plan to the event budget, and prepare role-matched managed-group schedules plus confirmed budget, bid, and placement changes |
| Promo Monitor | [xnurta-promo-monitor](skills/xnurta-promo-monitor/) | Promotion monitoring: compare hourly delivery with the normal pace, identify budget, efficiency, and inventory risks, and propose small confirmed adjustments |
| Promo Adjustment Reset | [xnurta-promo-reset](skills/xnurta-promo-reset/) | Promotion reset: recover human changes and pre-promotion values, then restore them all at once or stage the reset by post-promotion performance with preview and read-back |
| AI Managed Group Diagnosis | [xnurta-ai-managed-audit](skills/xnurta-ai-managed-audit/) | AI managed-group diagnosis: grade the campaigns in a managed group against a configurable success standard, deterministically, and give per-group configuration recommendations |

### Amazon DSP

A separate product over separate accounts: DSP advertisers, not Sponsored Ads stores. Each DSP tool needs its own permission - `get_dsp_perf` needs `amazon_dsp_performance_data:read`, `get_dsp_entity_metadata` needs `amazon_dsp_ads_configuration:read` and `get_dsp_operation_log` needs `amazon_dsp_ads_logs:read` - none of them granted at first authorization, so a connection that reads Sponsored Ads may have no DSP access, or only some of the DSP tools.

**Required (1)** — install it when you use the DSP tools:

| Xnurta Skill Hub official name | GitHub Skill ID | MCP Tool | Purpose |
|-------------------------------|-------|----------|---------|
| Amazon DSP Ads Query Tool | [xnurta-query-dsp](skills/xnurta-query-dsp/) | `get_dsp_entity_metadata` / `get_dsp_perf` / `get_dsp_operation_log` | Read DSP advertisers, orders (DSP campaigns), line items, creatives, audiences, products, supply sources, placements and deals: current configuration, performance over a date range, and change history. One advertiser per call |

**How to install** (either way):

- **Agents that can act on their own** (Claude Code / Codex / Cursor, etc.): point the AI at the [`skills/`](skills/) directory and say "install the required Skills" for the families you use (8 for Sponsored Ads, 1 for Amazon DSP); add optional Skills as needed.
- **Chat / UI-based assistants** (Claude web or desktop app, etc.): Settings → Skills → upload, one by one.

Per-skill versions are in [skills/manifest.json](skills/manifest.json); version history is in [CHANGELOG.md](CHANGELOG.md).

---

## Example prompts

- "How did all stores under my account perform yesterday? Surface the 5 issues that need attention most."
- "Top 10 campaigns by spend last week, with ACOS."
- "Compare these product lines over the past 30 days and suggest optimizations from an ad-structure and targeting-type perspective."
- "What did the AI auto-adjust bids on in the past 7 days, and why?"
- "Who changed this campaign's budget, and when?"
- "Create an AI managed group for these three SP campaigns. Show me the complete configuration before making the change."
- "Create a paused SP campaign for these ASINs. Show me the complete structure before making the change."
- "Change this managed group's target ACOS to 25%. Show the old and new values before applying it."
- "Change this campaign's daily budget to $100. Show me the campaign, current budget, and new budget before applying it."
- "Pause these keywords after confirming their store, campaign, and ad group."
- "Last month's DSP spend by order for this advertiser, with the platform, audience and agency fees broken out."

**Prompting tips**: be explicit about time range, dimensions, metrics, sorting, and top N; name the store; one intent per question — split complex asks into smaller ones.

---

## Current version boundaries

- **Writes take effect immediately**: managed-group and ad-entity writes directly change live configuration. Grant write or delete access only to trusted users; verify the profile, object, and exact change, obtain explicit confirmation where required, and read back the result.
- **Write scope**: the current version manages AI managed groups, creates SP/SB/SD campaigns and portfolios, and edits supported ad entities. Campaign budget, status, SP bidding strategy, placement adjustments, and AMC audience bid adjustments can be edited, including archiving through a status update. Using a separate campaign-delete operation is not supported.
- **Managed-group keyword lists**: when creating or editing an SP/SB managed group, you can reference existing keyword lists by ID for brand terms, competitor terms, target-harvest exclusions, and negative-targeting exclusions. The list-type fields for the two exclusions are read-only.
- **Other limits**: managed-group schedules can be read and written for SP/SB only. Existing templates can be read and applied, but reusable template definitions can only be created or edited in the platform. RBA rules can be read but not edited through MCP. Action space can switch from RBA to AI, but not from AI to RBA.
- **Amazon DSP is read-only**: DSP configuration, performance and change history can be read, one advertiser per call; nothing in DSP can be changed through MCP. Each DSP tool needs its own permission, and DSP figures are never added into Sponsored Ads totals, ACOS or ROAS.
- **Scope**: OAuth and MCP Token use the same server URL. Visible tools and accessible stores depend on your Xnurta account permissions and what you grant to the connection.
- **History**: queries can start up to 15 months back. See the [date-range limits](docs/installation.md#q-how-far-back-can-i-query) for per-request limits.
- **Not real-time**: data freshness follows the Xnurta platform's update cadence; performance data is daily by default, with hourly granularity available for supported AMS queries.

---

## Plugin installation

### Desktop apps

> In regular Claude Desktop or Claude on the web, use a [Custom Connector](docs/installation.md#claude-desktop--claude-claudeai-custom-connector-no-configuration-files) for Chat. A Custom Connector provides MCP Tools only; add Skills separately under **Settings → Skills**. On Claude Team or Enterprise, an organization Owner or Primary Owner must add the connector first. The marketplace flow below applies only to Claude Code Desktop.

#### Claude Code Desktop

1. Switch to the **Code** tab.
2. Select **+ → Plugins → Add plugin** next to the prompt box to open the plugin browser.
3. Under **Marketplaces**, add a repository and enter `Xnurta/Xnurta-MCP`.
4. Find and install **Xnurta MCP**. The plugin installs the MCP server and all 23 Skills together.

> Claude Code Desktop does not support the `/plugin` command. `/plugin` is for Claude Code CLI only; use the desktop plugin browser instead.

#### ChatGPT Desktop · Codex

1. Select **Plugins** in the left sidebar.
2. Select **Add → Add a marketplace** in the upper-right corner.
3. Enter `Xnurta/Xnurta-MCP` and add the marketplace.
4. In **Plugins**, find the marketplace you added and install **Xnurta MCP**.
5. Start a new Codex task. The MCP server and all 23 Skills will be available in the new task.

> ChatGPT Desktop Codex does not support `/plugin` or `/plugins`. `/plugins` is for Codex CLI only; use Plugins in the left sidebar of the desktop app.

Desktop UI references: [Claude Code Desktop](https://code.claude.com/docs/en/desktop#install-plugins) · [ChatGPT / Codex Plugins](https://learn.chatgpt.com/docs/plugins)

### Command-line CLI

#### Claude Code CLI

```text
/plugin marketplace add Xnurta/Xnurta-MCP
/plugin install xnurta-mcp@xnurta
```

#### Codex CLI

```bash
codex plugin marketplace add Xnurta/Xnurta-MCP
codex
```

In Codex CLI, enter `/plugins`, select **Xnurta MCP** from the `xnurta` marketplace, install it, and then start a new session.

The plugin installs the MCP server and all 23 Skills together. In Claude Code the plugin signs in with OAuth: the first time a tool is used, it opens the Xnurta sign-in page. In Codex the plugin reads the Token from `XNURTA_TOKEN`. To use an MCP Token in Claude Code, configure MCP manually as described in the [MCP Token setup](docs/installation.md#mcp-token).

### Generic MCP clients

See [Installation Guide · Option 3 · Manual setup](docs/installation.md#option-3--manual-setup) for OpenClaw, Hermes, Cursor, Cline, Cherry Studio, and other clients.

---

## Security note

> OAuth and MCP Token access are both limited by your Xnurta account permissions, authorized scope, and store range. Revoke OAuth access when it is no longer needed. Keep MCP Tokens secure and use environment variables where possible. If you notice suspicious access, revoke the authorization or disable the Token immediately.

---

## Related files

This repository is also a cross-platform plugin distribution package for Claude Code, ChatGPT Codex, and other MCP-compatible agents. It bundles the Skills and MCP Server configuration used by plugin installers.

| File | Purpose |
|------|---------|
| [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) | Claude Code marketplace catalog |
| [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) | Claude Code plugin descriptor |
| [`.agents/plugins/marketplace.json`](.agents/plugins/marketplace.json) | Codex marketplace catalog |
| [`.codex-plugin/plugin.json`](.codex-plugin/plugin.json) | Codex plugin descriptor |
| [`.mcp.json`](.mcp.json) | Claude Code MCP server configuration (OAuth sign-in) |
| [`docs/installation.md`](docs/installation.md) | Detailed installation and troubleshooting guide |
| [`skills/manifest.json`](skills/manifest.json) | Machine-readable Skills catalog |
