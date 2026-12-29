# Xnurta MCP Skills

Official Skills for use with Xnurta MCP.

Each Skill belongs to a **tool family**, and **Required / Optional is scoped to that family**: a customer
who uses only one family installs only that family's Required Skills. The family is `toolFamily` in
[`manifest.json`](manifest.json).

## Sponsored Ads (`sa`)

- **Required (8)**: core query, managed-group management, and ad-editing capabilities — always install these when you use the Sponsored Ads tools.
- **Optional (16)**: three tool-specific skills plus analysis playbooks for reports, product diagnosis, search terms, market data and promotions; install as needed.

### Required Skills

| Skill | Version | MCP Tool | Scope | Purpose |
|-------|---------|----------|-------|---------|
| [xnurta-query-ads-performance](xnurta-query-ads-performance/) | 1.5.1 | `get_ads_perf`, `get_ads_report` | `amazon_sa_performance_data:read` | Query ad performance metrics: spend, ACOS, ROAS, trends, rankings, period comparison, hourly (AMS) and keyword × placement breakdowns, plus Vendor ASIN metric semantics (shipped/ordered, distributorView/sellingProgram) |
| [xnurta-query-entity-metadata](xnurta-query-entity-metadata/) | 1.5.2 | `get_entity_metadata` | `amazon_sa_ads_configuration:read` | Query entity configuration and delivery status, campaign budget usage (remaining budget / budget status / capped time), category and brand targeting IDs, SB and SD creation entities, managed-group schedules, enabled campaign automation-rule types, and rule-mode rule configuration |
| [xnurta-query-operation-log](xnurta-query-operation-log/) | 1.4.1 | `get_operation_log` | `amazon_sa_ads_logs:read` | Query operation logs: human and AI bid, budget, and status changes (including the timestamp timezone rules) |
| [xnurta-create-ai-group](xnurta-create-ai-group/) | 1.3.1 | `create_sd_ai_managed_group` / `save_sp_sb_ai_managed_group` / `save_sp_sb_ai_group_schedule` / `get_ai_group_template` / `get_sp_sb_ai_personality_recommendation` | `amazon_sa_managed_group:write` | Create SP, SB, or SD AI managed groups, optionally from a platform template recommended by campaign purpose, and with an SP/SB schedule |
| [xnurta-edit-ai-group](xnurta-edit-ai-group/) | 1.3.1 | `edit_sd_ai_managed_group` / `save_sp_sb_ai_managed_group` / `save_sp_sb_ai_group_schedule` / `get_ai_group_template` / `get_sp_sb_ai_personality_recommendation` | `amazon_sa_managed_group:write` | Edit one or multiple AI managed groups, apply templates (recommended by campaign purpose), manage SP/SB schedules |
| [xnurta-delete-ai-group](xnurta-delete-ai-group/) | 1.1.1 | `delete_ai_managed_group` | `amazon_sa_managed_group_delete:write` | Delete a managed group and release or migrate its campaigns |
| [xnurta-edit-ads](xnurta-edit-ads/) | 1.3.3 | `batch_update_ads` | `amazon_sa_campaign_edit:write` | Edit campaign budget / state / bidding / portfolio membership, portfolio budgets and dates, campaign name / end date, ad group state / name / default bid, keywords, targets, promoted products and negatives, including keyword-list expansion (33 routes, 16 may need two-phase confirmation) |
| [xnurta-create-campaign](xnurta-create-campaign/) | 1.2.3 | `create_sp_sb_campaign` / `create_sd_campaign` / `create_sp_ad_group` / `create_sb_ad_group` / `create_sd_ad_group` / `create_portfolio` | `amazon_sa_campaign_create:write` | Create new SP / SB / SD campaigns, add ad groups to existing campaigns, create portfolios |

### Optional Tool Skills

| Skill | Version | MCP Tool | Scope | Purpose |
|-------|---------|----------|-------|---------|
| [xnurta-manage-keyword-list](xnurta-manage-keyword-list/) | 1.0.3 | `get_keyword_list` / `create_keyword_list` / `update_keyword_list` / `delete_keyword_list` | `amazon_sa_keywords_list:write` | Manage keyword lists: search, create, edit, share and delete; referenced by ID from campaigns, ad groups and managed groups |
| [xnurta-manage-sa-labels](xnurta-manage-sa-labels/) | 1.0.3 | `query_labels` / `query_label_resources` / `save_labels` / `delete_labels` / `manage_label_resources` | `amazon_sa_label:write` | Manage labels on campaigns, keywords and ASINs: search and inspect, create manual / rule / automatic labels, edit, move, delete, and attach or detach resources |
| [xnurta-manage-product-lines](xnurta-manage-product-lines/) | 1.0.1 | `query_product_lines` / `save_product_lines` / `delete_product_lines` / `manage_product_line_asins` | `amazon_sa_label:write` | Manage product lines (the two-level tree on the Product Lines page): list with children, ASIN counts, creator and updater; list a product line's ASINs; look up which lines hold given ASINs; create, rename, change shops and move lines; delete lines; add, remove, replace or clear the ASINs of a line. Writes run at once and cannot be undone |
| [xnurta-query-market-data](xnurta-query-market-data/) | 1.2.0 | `get_market_search_perf` / `get_aba_search_term_rank` / `get_peer_benchmark` / `get_market_insight` | `sqp:read` (SQP / ABA) + `benchmark:read` (peer benchmark), each with its own menu permission; `get_aba_search_term_rank` only needs `amazon_sa_performance_data:read`; `market_insight:read` (Market Insight, no menu permission) | Weekly SQP / ABA demand, own share and top-3; ABA rank and top-3 of named terms without SQP access (Seller or Vendor); weekly or monthly brand peer benchmarks, single store per call. Market Insight reports: share of voice and rank on the search results page by brand, ASIN or keyword, report settings and quota |

### Optional Skills

Advanced analyses built on the required query Skills — add as needed once those are installed:

| Skill | Version | Purpose |
|-------|---------|---------|
| [xnurta-weekly-ads-report](xnurta-weekly-ads-report/) | 1.2.1 | Weekly ads report: KPI card with WoW comparison, 7-day trend, anomaly summary, top movers, next-week actions |
| [xnurta-monthly-ads-report](xnurta-monthly-ads-report/) | 1.3.1 | Monthly ads report: full-month KPIs (MoM + YoY), structural breakdown, product and keyword analysis, next-month recommendations |
| [xnurta-ads-structure-analysis](xnurta-ads-structure-analysis/) | 1.2.1 | Structure analysis: break down spend and efficiency by campaign type / marketplace / portfolio / weekday / hour-of-day and locate structural mismatches |
| [xnurta-product-diagnosis](xnurta-product-diagnosis/) | 1.3.1 | Product diagnosis: portfolio tiering plus a separate lifecycle stage (SP advertising age + 12-week total-sales trend), variant comparison, diagnostic cards for underperformers, keep/optimize/cut recommendations |
| [xnurta-asin-deep-dive](xnurta-asin-deep-dive/) | 1.2.0 | **Install `xnurta-query-market-data` alongside it** (`sqp:read` + `benchmark:read`); each missing scope only switches off its own tool (no `sqp:read` -> substitute path for the SQP / ABA modules; no `benchmark:read` -> no peer background). Single-ASIN deep dive: traffic and ad structure, variants, stock and ACOS mechanism; use platform SQP / ABA and available competitorProduct data first, brand peer benchmarks only as context, SellerSprite for broader comparisons |
| [xnurta-search-term-diagnosis](xnurta-search-term-diagnosis/) | 1.2.0 | Search-term diagnosis: tag search terms by orders, brand / non-brand and keyword / ASIN; report spend distribution, negative and harvest candidates and fragmented exact keywords, with thresholds from the store's order value and target ACOS |
| [xnurta-sqp-insight](xnurta-sqp-insight/) | 1.1.0 | **Needs `sqp:read`** (SQP / ABA), which is a separate permission from the ad-data one - without it this Skill has nothing to read. Targeted SQP and ABA diagnosis for selected terms or ASINs; MCP-only, read-only |
| [xnurta-category-scorecard](xnurta-category-scorecard/) | 1.1.0 | **Needs `sqp:read` + `benchmark:read`**, both separate from the ad-data permission; each missing one only switches off its own half (no `sqp:read` -> no market side; no `benchmark:read` -> no peer ranges). Performance and matched brand peer ranges for a specified category or confirmed ASIN set; MCP-only, read-only |
| [xnurta-promo-prep](xnurta-promo-prep/) | 1.1.1 | Promo prep: check stock against event demand, portfolio caps, campaigns already out of budget and managed-group schedules; size the push to the user's event budget; prepare role-matched dated schedules for eligible SP/SB managed groups (Promotion sales boost only for head groups the user confirms; others on Drive growth or kept on Optimize ROAS) and budget / bid / top-of-search raises for the rest, with a product-line summary, preview and change log |
| [xnurta-promo-monitor](xnurta-promo-monitor/) | 1.1.1 | Promo monitor: on event days, read today's hourly pace and budget usage against a normal day, flag winners about to run out of budget, spend without orders, campaigns over the limit, low stock and today's pauses, and propose small capped moves for the user's current goal; answers "can I pause these targets" and "restocks next week - keep spending?" |
| [xnurta-promo-reset](xnurta-promo-reset/) | 1.2.0 | Promo reset: find every bid, budget, placement and managed-group setting a person changed for a promotion and its pre-promo value from the operation log, restore all at once or, as the user chooses, suggest restore now / step down over days / customer decides from post-promo performance; or restore from the customer's own uploaded record; then apply with preview and read-back |
| [xnurta-ai-managed-audit](xnurta-ai-managed-audit/) | 1.1.1 | AI managed-group audit: deterministic grading of managed campaigns against a configurable success standard, plus per-group configuration recommendations |

## Amazon DSP (`dsp`)

A separate product over separate accounts: DSP advertisers, not Sponsored Ads stores. Each DSP tool
needs its own scope - `get_dsp_perf` `amazon_dsp_performance_data:read`, `get_dsp_entity_metadata`
`amazon_dsp_ads_configuration:read`, `get_dsp_operation_log` `amazon_dsp_ads_logs:read` - none of them
**granted at first authorization**, so a token that reads Sponsored Ads may have no DSP access.

- **Required (1)**: the DSP read Skill - install it when you use the DSP tools.
- **Optional (0)**: none yet.

### Required Skills

| Skill | Version | MCP Tool | Scope | Purpose |
|-------|---------|----------|-------|---------|
| [xnurta-query-dsp](xnurta-query-dsp/) | 1.0.3 | `get_dsp_entity_metadata` / `get_dsp_perf` / `get_dsp_operation_log` | `amazon_dsp_ads_configuration:read` (configuration) / `amazon_dsp_performance_data:read` (performance) / `amazon_dsp_ads_logs:read` (change history) | Read DSP advertisers, orders (DSP campaigns), line items, creatives, audiences, products, supply sources, placements and deals: current configuration, performance over a date range, and change history. One advertiser per call |


## Versions

- **For programs**: [`manifest.json`](manifest.json) is the machine-readable version list (each entry carries `name`, `version`, `toolFamily` (`sa` / `dsp`), `required` — **scoped to that family** — `mcp_tools` (array), `scopes` (array), `path`, `description`), available at a stable address:

  ```
  https://raw.githubusercontent.com/Xnurta/Xnurta-MCP/main/skills/manifest.json
  ```

- **For humans**: each Skill's version is in the `metadata.version` field of its `SKILL.md` frontmatter; overall history is in [CHANGELOG.md](../CHANGELOG.md) — that path resolves in the published layout (`skills/README.md` next to the repository root `CHANGELOG.md`), not when browsing this folder in the source repository.
- **For AI agents**: when installing, updating, or configuring Skills from this repository, compare each installed Skill's local `SKILL.md` `metadata.version` with the matching entry in the manifest above. If the local version is lower, list the outdated Skills and tell the user to update them. Do not repeat this check during normal MCP queries.
- **Release baseline**: when preparing a release, use the online `manifest.json` on the `main` branch as the version baseline. Combine multiple local fixes in the same unreleased batch into one version bump instead of incrementing from an unpublished local version.
- On every release, `manifest.json` and the frontmatter are updated together, with a matching git tag / GitHub Release.

## Installation

- **Agents that can act on their own** (Claude Code, ChatGPT Codex, Cursor, etc.): point the AI at a skill directory and say "install this". **Pick the tool family you actually use first** (`toolFamily` in the manifest), install that family's `required: true` entries, then add its optional ones as needed. Sponsored Ads has 8 required today; a customer who uses only one family never needs the other family's required Skills.
- **Chat / UI-based assistants** (Claude web or desktop app, etc.): add them manually in each client's settings (in Claude, for example: Settings → Skills → upload, one by one).

## Directory layout

```
skills/
├── manifest.json              # machine-readable version list
├── xnurta-query-ads-performance/     # required
├── xnurta-query-entity-metadata/     # required
├── xnurta-query-operation-log/       # required
├── xnurta-create-ai-group/           # required
├── xnurta-edit-ai-group/             # required
├── xnurta-delete-ai-group/           # required
├── xnurta-edit-ads/                  # required
├── xnurta-create-campaign/           # required
├── xnurta-manage-keyword-list/       # optional
├── xnurta-manage-sa-labels/          # optional
├── xnurta-manage-product-lines/      # optional
├── xnurta-query-market-data/         # optional
├── xnurta-weekly-ads-report/         # optional
├── xnurta-monthly-ads-report/        # optional
├── xnurta-ads-structure-analysis/    # optional
├── xnurta-product-diagnosis/         # optional
├── xnurta-asin-deep-dive/            # optional
├── xnurta-search-term-diagnosis/     # optional
├── xnurta-sqp-insight/               # optional
├── xnurta-category-scorecard/        # optional
├── xnurta-promo-prep/                # optional
├── xnurta-promo-monitor/             # optional
├── xnurta-promo-reset/               # optional
└── xnurta-ai-managed-audit/          # optional
```

Each Skill is a self-contained directory with a `SKILL.md` (name / description / metadata.version and methodology) and `references/` (field references, example queries, etc.).
