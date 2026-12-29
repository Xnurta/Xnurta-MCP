# Changelog

This file tracks version changes for Xnurta MCP Skills and the accompanying documentation.

## [Unreleased]

### Added

- **Market Insight: `xnurta-query-market-data` `1.1.1` -> `1.2.0`** - the Skill now covers `get_market_insight` (permission `market_insight:read`, no menu permission): share of voice, page rank and result counts by brand, ASIN and keyword, read from the Market Insight reports the user can see. New reference `references/market-insight.md`: the ten operations and which take a dimension, finding the report first (pass `reportVersions: [1, 2]` to include legacy reports; a lookup by name searches current-version reports only), the query fields, sorting and paging, quota, and the error messages.
- **Which source answers which question** (`xnurta-query-market-data`): share of voice and page rank come from Market Insight; impression, click, cart and purchase share from SQP; search frequency rank and top-3 clicked ASINs from ABA; spend and Top-of-search impression share from ad performance. Two pairs look alike and are different numbers - Market Insight share of voice vs SQP impression share, and Market Insight top-of-search share of voice vs the ads Top-of-search impression share. Report them side by side; never substitute one for the other.
- **Product lines: new Skill `xnurta-manage-product-lines` `1.0.1`** - covers the four product line tools `query_product_lines`, `save_product_lines`, `delete_product_lines` and `manage_product_line_asins` (permission `amazon_sa_label:write`, the same one labels use). Read: list product lines with children, ASIN counts, creator and updater; page the children of one line; list the ASINs of a line; look up which lines hold given ASINs. Write: create a top-level or child line, rename, change shops, move a child; delete lines; add, remove, replace or clear the ASINs of a line. Writes run at once and cannot be undone. `remove` follows ASIN permissions: bindings for ASINs you have no permission for are kept and counted in `noPermissionRelationCount`.

### Changed

- **Tool availability in `xnurta-query-market-data`**: the four tools sit behind four scopes, so the Skill checks for the tool the question needs rather than for `get_ads_perf`. A tool missing from `capabilities` is reported as unavailable on this connection, with the scope it needs named but not asserted as the cause.
- **Tool availability, all Sponsored Ads Skills**: the shared rule no longer stops when `get_ads_perf` is missing. Each tool sits behind its own permission, so a Skill checks for the tool the task needs. `get_user_authorized_context` needs no permission and tells the two cases apart: if it is there, the connector works - a tool missing from `capabilities` is named and the Skill continues with what it has, without asking to reconnect; if it is missing too, the connector is not connected and the Skill stops and asks the user to reconnect. Skill versions are unchanged.
- **`xnurta-query-entity-metadata` `1.5.1` -> `1.5.2`**: says where product line questions go. The product lines of an ASIN in the shops you pass are read here (`entity: asin`, `productLines`); a lookup across shops, the product line tree, a line's ASINs and all edits go to `xnurta-manage-product-lines`.
- **`xnurta-manage-sa-labels` `1.0.2` -> `1.0.3`**: states that a label is not a product line and points to `xnurta-manage-product-lines`.
- **`xnurta-query-dsp` `1.0.1` -> `1.0.3`**: audience rows from `get_dsp_perf` carry `audienceName` - read the name from the row. `audienceId` can be a raw report segment id when the audience catalog has no match; looking such an id up returns no rows, which is not an error. Audience rows can overlap, so their metrics are never added into a total.

## [1.5.0] - 2026-12-17

### Added

- **Amazon DSP, read-only: `xnurta-query-dsp` `1.0.0`** - a new Skill for the three DSP tools `get_dsp_entity_metadata`, `get_dsp_perf` and `get_dsp_operation_log` (one permission per tool, separate from Sponsored Ads: `get_dsp_perf` needs `amazon_dsp_performance_data:read`, `get_dsp_entity_metadata` needs `amazon_dsp_ads_configuration:read` and `get_dsp_operation_log` needs `amazon_dsp_ads_logs:read`). It covers advertisers, orders (DSP campaigns), line items, creatives, audiences, products, supply sources, placements and deals: current configuration, performance over a date range, and change history, one advertiser per call. Order-level reports include the fee breakdown (platform, audience, agency and third-party fees, plus AI-managed spend) and the off-Amazon conversion counts. **Pass every id as a JSON string** - DSP ids are 18 digits and lose precision as numbers.
- **Tool families in `skills/manifest.json`.** Each entry now carries `toolFamily` (`sa` = Sponsored Ads, `dsp` = Amazon DSP), and `required` is scoped to the family: a customer who uses only one family installs only that family's required Skills (8 for Sponsored Ads, 1 for DSP).
- **Reporting across sources** (`xnurta-query-ads-performance`, `xnurta-query-entity-metadata`, `xnurta-query-operation-log`, `xnurta-query-dsp`): when one answer spans two tools, each source is reported on its own as not queried, failed, partial or complete. A partial result - pages left, a truncated flag, missing stores or windows - is never presented as the requested scope, a missing row is never a zero row, and the earliest change returned is never called the first change.
- **Wide runs ask for their scope first** (the 11 analysis and promotion Skills): before a store-wide pull, the Skill says roughly how many calls it takes and how spend is spread, and lets the user pick the scope. Unattended runs cover the entities carrying the first 80% of spend and say so in the first lines; totals stay store-wide either way.

### Changed

- **Sponsored Ads Skills settle the product first.** The query and analysis Skills now decide Sponsored Ads vs DSP before choosing a tool: DSP questions go to `xnurta-query-dsp`, ids never cross between the two (`profileId` is Sponsored Ads, `advertiserId` is DSP), and DSP is never folded into Sponsored Ads spend, sales, ACOS, ROAS or share. When DSP may be in scope but was not queried, the answer says so.
- **SB managed groups**: ACOS priority mode, placement bid adjustments and dayparting are now supported on SB as well as SP. ACOS priority mode no longer depends on the Maintain Stability objective; it takes effect only with performance bidding on in AI mode and Auto Pacing off. A batch edit can turn it on but not off - turn it off one group at a time.
- **Market data pages**: `get_market_search_perf` and `get_aba_search_term_rank` return at most 1,000 rows per call. When `data.hasNextPage` is true the page is not the answer - repeat the call with `offset` = `data.nextOffset`, or narrow the terms and dates. ABA columns now come on weekly rows of both grains (repeated per ASIN on `marketAsinQuery`, so read them once per term and week). An unsupported marketplace is rejected as invalid parameters, not returned empty.
- **Promotions never raise a ceiling on a bundled yes** (`xnurta-promo-prep`, `xnurta-promo-monitor`, `xnurta-promo-reset`): portfolio budget caps and managed-group total budgets are reported, not raised by default; a raise needs its own confirmation and never rides in a batch, and the store budget cap is never touched. `xnurta-promo-prep`'s health check is now tiered: stock, budget ceilings, managed groups, the reference event and guardrails always run; brand / non-brand terms run over the agreed analysis set; the product-line breakdown and recent pauses run only when asked.
- **Operation-log counts** in the report Skills group by `operationType` (shown as `operationTypeText`); log rows carry no `actionType`.
- `get_entity_metadata`: creative `fileType` / `assetSubType` filters take formats and sub types (`PNG`, `MP4`, `LOGO` ...); `IMAGE` / `VIDEO` are rejected with `invalid_params`.
- **Versions.** Skills whose content changed move up a minor version: `xnurta-query-ads-performance` `1.4.13` -> `1.5.0`, `xnurta-query-entity-metadata` `1.4.14` -> `1.5.0`, `xnurta-query-operation-log` `1.3.11` -> `1.4.0`, `xnurta-create-ai-group` `1.2.9` -> `1.3.0`, `xnurta-edit-ai-group` `1.2.9` -> `1.3.0`, `xnurta-delete-ai-group` `1.0.13` -> `1.1.0`, `xnurta-query-market-data` `1.0.5` -> `1.1.0`, `xnurta-weekly-ads-report` `1.1.8` -> `1.2.0`, `xnurta-monthly-ads-report` `1.2.6` -> `1.3.0`, `xnurta-ads-structure-analysis` `1.1.9` -> `1.2.0`, `xnurta-product-diagnosis` `1.2.7` -> `1.3.0`, `xnurta-asin-deep-dive` `1.0.2` -> `1.1.0`, `xnurta-search-term-diagnosis` `1.1.1` -> `1.2.0`, `xnurta-sqp-insight` `1.0.4` -> `1.1.0`, `xnurta-category-scorecard` `1.0.4` -> `1.1.0`, `xnurta-promo-prep` `1.0.2` -> `1.1.0`, `xnurta-promo-monitor` `1.0.1` -> `1.1.0`, `xnurta-promo-reset` `1.1.2` -> `1.2.0`, `xnurta-ai-managed-audit` `1.0.1` -> `1.1.0`. Unchanged: `xnurta-edit-ads` `1.3.2`, `xnurta-create-campaign` `1.2.2`, `xnurta-manage-keyword-list` `1.0.2`, `xnurta-manage-sa-labels` `1.0.1`.
- `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and `.codex-plugin/plugin.json` move `v1.4.3` -> `v1.5.0`; `skills/manifest.json` follows.

## [1.4.3] - 2026-12-08

### Added

- **`get_aba_search_term_rank`** - a standalone ABA search-term tool, documented in **`xnurta-query-market-data` `1.0.2` -> `1.0.5`**: ABA weekly search-term rank and the top-3 clicked ASINs, with the three ways the data can be missing (no row for the week, a rank with no top-3 attached, and a week that is simply absent from the range) kept apart, because they mean different things and only one of them is "no demand". The Skill's `mcp_tools` and permissions follow.
- **Response self-description.** Successful responses can carry `meta.actions` and failures `recoveryActions`: complete, ready-to-submit follow-up calls. The Skills now say which call produces which, and - just as important - which produce none:
  - `next` on every paginated read, but **not** on `query_labels` / `query_label_resources` (their paging lives in `data`, not `meta`) and not on `get_market_search_perf`, which truncates rather than paginates.
  - `split` / `narrow` on `get_operation_log` when the result is incomplete, with the thresholds (a dominant `operationType` at >= 80% over at least 20 ad-log rows) and the fact that a single-entity `split` is still not promised to be pageable.
  - `alternate` on `get_ads_perf` when a recent daily campaign query comes back empty. **Check it before submitting**: it keeps your `metrics`, `orderBy` and filters, and hourly has no DPV, video or impression-share columns, so resubmitting unchanged fails with `unknown field`. AI metrics are null at hour grain, and rolling hours back up to a day means summing the additive metrics and recomputing every ratio.
  - `readBack` after a write, pointing at `get_entity_metadata`. Not on `create` / `copy` / `createFromKeywordList`, not on Phase 1 of a two-phase route, not on a failed call (`ambiguous_write` included), and not from the label or keyword-list tools at all. It is **one page**, and on `updateBusinessPlacementBid` / `updateOffAmazonStrategy` its `select` carries no field for what you changed - so following it is not by itself proof.
  - `recover` only on `profile_out_of_range` and the unauthorized-profile form of `invalid_params`; retry over the **intersection** of what you asked for and what is still authorized, never over the whole authorized list.
- **`capabilities` and `intentRoutes`** on `get_user_authorized_context`: the tools this connection can actually see, and a plain-language routing table. A tool missing from `capabilities` is unavailable - say so rather than calling it to find out. `intentRoutes.arguments` is a **template** with `<...>` placeholders, the one place the "submit as-is" rule does not apply.
- **`xnurta-ai-managed-audit` Mode C**: an HTML report output, alongside nine corrections found by running the audit for real.

### Changed

- **The Skill tree was reorganised.** Shared reference text is now generated from one source, so the same rules cannot drift between Skills: `platform-notes.md` is split into nine files (auth and scopes, errors, pagination, dates and time zones, currency and ratios, tool selection, empty and inflated results, common pitfalls, naming), `xnurta-query-entity-metadata`'s field reference into six, and `xnurta-ai-managed-audit`'s reference implementation moved from a fenced block into a `.py` file. `xnurta-product-diagnosis`'s SKILL.md went from 774 lines to 318, the rest moving into references. Reference files that several Skills had been sharing by name but not by content were renamed apart.
- **Search-term reports are scoped to the ad types you select.** Omitting `queryType` returns the SP/SB set; for SD matched targets, select `sponsoredDisplay` explicitly in a `campaign.campaignType_` filter and omit `queryType` or use `product`.
- **Every Skill moves up one patch**, so an installed copy is reported as outdated and replaced: `xnurta-query-ads-performance` `1.4.12` -> `1.4.13`, `xnurta-query-entity-metadata` `1.4.13` -> `1.4.14`, `xnurta-query-operation-log` `1.3.10` -> `1.3.11`, `xnurta-create-ai-group` `1.2.8` -> `1.2.9`, `xnurta-edit-ai-group` `1.2.8` -> `1.2.9`, `xnurta-delete-ai-group` `1.0.12` -> `1.0.13`, `xnurta-edit-ads` `1.3.1` -> `1.3.2`, `xnurta-create-campaign` `1.2.1` -> `1.2.2`, `xnurta-manage-keyword-list` `1.0.1` -> `1.0.2`, `xnurta-weekly-ads-report` `1.1.7` -> `1.1.8`, `xnurta-monthly-ads-report` `1.2.5` -> `1.2.6`, `xnurta-ads-structure-analysis` `1.1.8` -> `1.1.9`, `xnurta-product-diagnosis` `1.2.6` -> `1.2.7`, `xnurta-asin-deep-dive` `1.0.1` -> `1.0.2`, `xnurta-search-term-diagnosis` `1.1.0` -> `1.1.1`, `xnurta-sqp-insight` `1.0.3` -> `1.0.4`, `xnurta-category-scorecard` `1.0.3` -> `1.0.4`, `xnurta-promo-prep` `1.0.1` -> `1.0.2`, `xnurta-promo-monitor` `1.0.0` -> `1.0.1`, `xnurta-promo-reset` `1.1.1` -> `1.1.2`, `xnurta-ai-managed-audit` `1.0.0` -> `1.0.1`, `xnurta-manage-sa-labels` `1.0.0` -> `1.0.1`.
- `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and `.codex-plugin/plugin.json` move `v1.4.2` -> `v1.4.3`; `skills/manifest.json` follows.

## [1.4.2] - 2026-12-01

### Added

- **`xnurta-manage-sa-labels` `1.0.0`** - the five label tools (`query_labels`, `query_label_resources`, `save_labels`, `delete_labels`, `manage_label_resources`). Search and inspect labels, create manual / rule / automatic ones, rename, change shops, permission or owner, move children, and attach or detach campaigns, keywords and ASINs. **All five sit behind `amazon_sa_label:write`, the two read tools included** - there is no read-only label scope. The scope only decides whether the tools can be called; each label is checked again on its own, and reading needs any one of its shops while writing needs all of them. An operation that would touch more than 200 labels is refused outright, nothing written.
- **`xnurta-ai-managed-audit` `1.0.0`** - AI managed-group diagnosis: deterministic grading of a group's campaigns against a configurable success standard, with per-group configuration recommendations. A customer can supply their own standard, bound to their account.

### Changed

- **`xnurta-query-entity-metadata` `1.4.12` -> `1.4.13`.** Campaign rows now carry eight flat budget-usage fields that need no parameters (`currentBudgetUsagePercentage`, `remainingBudget`, `budget`, `usageUpdatedTime` and the four `eod*`), so "how much budget is left right now" needs no dates - but **a non-empty `select` that names none of the eight skips the budget-usage lookup entirely**, which is how a store with a budget returns an empty answer. Adds the `campaignLabel` / `keywordLabel` filters with their own limits (page size <= 200, a two-key ordering whitelist, and a skipped metadata lookup), and records that `amazonCampaignId` can be `null` - that means "not assigned yet", not "no such campaign".
- `xnurta-edit-ai-group` `1.2.7` -> `1.2.8`, `xnurta-edit-ads` `1.3.0` -> `1.3.1`.
- **Every other Skill whose content changed moves up one patch**, so an installed copy is reported as outdated and gets replaced: `xnurta-query-ads-performance` `1.4.11` -> `1.4.12`, `xnurta-query-operation-log` `1.3.9` -> `1.3.10`, `xnurta-create-ai-group` `1.2.7` -> `1.2.8`, `xnurta-create-campaign` `1.2.0` -> `1.2.1`, `xnurta-manage-keyword-list` `1.0.0` -> `1.0.1`, `xnurta-query-market-data` `1.0.1` -> `1.0.2`, `xnurta-weekly-ads-report` `1.1.6` -> `1.1.7`, `xnurta-monthly-ads-report` `1.2.4` -> `1.2.5`, `xnurta-ads-structure-analysis` `1.1.7` -> `1.1.8`, `xnurta-product-diagnosis` `1.2.5` -> `1.2.6`, `xnurta-asin-deep-dive` `1.0.0` -> `1.0.1`, `xnurta-sqp-insight` `1.0.2` -> `1.0.3`, `xnurta-category-scorecard` `1.0.2` -> `1.0.3`, `xnurta-promo-reset` `1.1.0` -> `1.1.1`. `xnurta-delete-ai-group`, `xnurta-search-term-diagnosis` and `xnurta-promo-monitor` are unchanged.
- **Operation log**, corrections to match the server: `placement` is no longer an `idEntity` and is refused with a message naming the replacement; an `idEntity` or `idType` outside the list is refused; `aiGroup` rejects filtering by `actionType`, `operationType`, mixed-`idEntity` `resourceIds`, and `portfolio` / `productLine` resources - **with only `aiGroup` in `entities` the call fails, while a mixed or omitted `entities` silently skips the managed-group half and says so only in `meta.hint`**; and `placementTypes` collapses an omitted `entities` to `["placement"]`.
- **SQP and market data**, corrections to match the server: an unauthorized SP-API store returns its stored rows rather than an error; the note splits by `marketOnly`, and a market-only pull's rows are cross-store market data that stay usable; the authorization lookup runs on a short timeout and falls back to `UNKNOWN`, which writes no note - so **a missing note is not an authorized store**.
- Hourly AI metrics: the unconditional "always 0" / "always null" statements are gone (the sentinel differs by server version), and a reversed filtering instruction is corrected.
- The four budget metrics being retired - including the budget active-time average - are removed wherever Skills used them; a budget-constrained verdict now rests on `campaignServingStatus_`.
- Store-level TACOS and ASIN-grain TACOS are separated and labelled, and the ASIN grain is stated to carry **SP and SD only** (SB has no ASIN to attribute to), so it is never presented as the account's ad spend.
- `xnurta-edit-ads` and `xnurta-ai-managed-audit` main files are English-only again.
- A Skill checker and a metrics registry now run over the Skill tree in the source repository, and the conflicts they found are resolved.
- README and the installation guide: 21 -> 23 Skills, and the tiers are now **Required (8) / optional tool Skills (3) / optional (12)** - the previous counts had drifted from the tables they labelled.
- `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and `.codex-plugin/plugin.json` move `v1.4.1` -> `v1.4.2`; `skills/manifest.json` follows.

## [1.4.1] - 2026-11-26

### Changed

- Release `v1.4.0` -> `v1.4.1` in the Claude and Codex plugin manifests. `skills/manifest.json` moves to `v1.4.1` as well; it had been left at `v1.3.6`.
- **`xnurta-sqp-insight` `1.0.0` -> `1.0.2`: now MCP-only and read-only.** The local Python scripts are removed; the Skill reads SQP / ABA through `get_market_search_perf` and uses `get_ads_perf` / `get_operation_log` only as context. It diagnoses selected search terms or ASINs (default: the last four complete weeks). **The plan mode is removed** - no bid, budget or top-of-search sizing and no write-ready rows; edits go through the edit Skills as a separate request.
- **`xnurta-category-scorecard` `1.0.0` -> `1.0.2`: now MCP-only and read-only.** The local Python scripts are removed. It covers one specified category or a confirmed ASIN set: own ad performance plus matched brand peer ranges (P25 / P50 / P75). **Whole-store category scoring and the budget plan are removed.** The 2-by-2 (Scale / Fix ad cost / Fix listing / Fix first) is kept, but only when both axes are verified over the same weeks and scope; the market axis needs `sqp:read`, and without it the rest of the report is still delivered.
- `xnurta-query-market-data` `1.0.0` -> `1.0.1`: ABA columns come only from weekly `marketSearchQuery` rows (`marketAsinQuery` and aggregated rows carry none), and an empty SQP result is reported as "tenant onboarding status to be confirmed" rather than as no demand.
- `xnurta-monthly-ads-report` and `xnurta-search-term-diagnosis`: routing text updated to the narrower scope of the two Skills above; versions unchanged.
- Claude Code plugin: `.mcp.json` now signs in with OAuth instead of reading `XNURTA_TOKEN` - existing plugin users sign in once in the browser after updating. Codex keeps `XNURTA_TOKEN`. To use an MCP Token in Claude Code, configure MCP manually (see the installation guide).
- `.claude-plugin/plugin.json` declares `license` (MIT), `privacyPolicyUrl`, `homepage` and `repository`; the plugin now has a listing icon.
- All Skill files use LF line endings, enforced by `.gitattributes`.
- `xnurta-create-ai-group`, `xnurta-edit-ai-group` and `xnurta-weekly-ads-report`: placeholders such as `+$num` and `$Y` are written without a `$` sign, so they cannot be read as environment variables; versions unchanged.

## [1.4.0] - 2026-11-24

### Added

- Five new Skills, all at `1.0.0`:
  - `xnurta-query-market-data` - Amazon market and peer data outside the account: SQP / ABA search-term demand, share and ABA top-3 via `get_market_search_perf`, and brand peer benchmarks (P25 / P50 / P75) via `get_peer_benchmark`. **Needs two new scopes, `sqp:read` and `benchmark:read`, each with its own menu permission** - a token issued before they existed has neither and must be re-authorized.
  - `xnurta-category-scorecard` - compare every category against the market and brand peers, produce category plays, peer goal ranges and a budget plan. Read-only; execution goes to `xnurta-edit-ads` after confirmation.
  - `xnurta-sqp-insight` - SQP market diagnosis plus a one-category growth or efficiency plan. Diagnose is read-only; plan writes only confirmed rows through the edit Skills.
  - `xnurta-asin-deep-dive` - single-ASIN deep dive: traffic and ad structure, variants, stock and ACOS mechanism attribution, with platform SQP / ABA first and SellerSprite for broader comparisons.
  - `xnurta-manage-keyword-list` - create, read, edit and delete keyword lists that campaigns and managed groups reference by id.

### Changed

- `xnurta-edit-ads` `1.2.0` -> `1.3.0`: keyword lists can be expanded into new keywords and negatives on live campaigns (`fromKeywordList`), with the route count and two-phase confirmation set updated.
- `xnurta-create-campaign` `1.1.0` -> `1.2.0`: campaigns and ad groups can be created from a keyword list (`createFromKeywordList`).
- `xnurta-search-term-diagnosis` `1.0.4` -> `1.1.0`: a negative candidate is now verified over 60 / 90 days before it becomes an action, and checked against keywords already running in the ad groups it spent in - an enabled keyword there means pause or lower the bid, not negate.
- `xnurta-create-ai-group` and `xnurta-edit-ai-group` `1.2.6` -> `1.2.7`: a template's automation rules now merge per rule number instead of being replaced wholesale, the `isSelf=2` check runs on the merged result, and a schedule's `aiAutomation` rejects any explicit non-zero status.
- `xnurta-query-entity-metadata` `1.4.11` -> `1.4.12`, `xnurta-delete-ai-group` `1.0.11` -> `1.0.12`, `xnurta-monthly-ads-report` `1.2.3` -> `1.2.4`, `xnurta-product-diagnosis` `1.2.4` -> `1.2.5`, `xnurta-promo-prep` `1.0.0` -> `1.0.1`.
- `xnurta-query-ads-performance`, `xnurta-query-operation-log`, `xnurta-weekly-ads-report`, `xnurta-ads-structure-analysis`, `xnurta-promo-monitor` and `xnurta-promo-reset` are unchanged.

## [1.3.7.1] - 2026-11-18

### Added

- Added `xnurta-promo-prep` `1.0.0` and `xnurta-promo-monitor` `1.0.0` for event readiness planning, role-matched managed-group schedules, hourly pacing checks, and confirmed in-event adjustments.

### Changed

- Updated `xnurta-promo-reset` to `1.1.0` with complete change-log recovery, schedule-aware restoration, stale checks, resumable execution, undo planning, and customer-facing structured/HTML reports.
- Aligned `xnurta-edit-ai-group` with active-schedule updates used by the promotion workflows.

## [1.3.7] - 2026-11-10

### Added

- `xnurta-query-entity-metadata` adds five new entity types — `brandEntity`, `store`, `pageAsins`, `asset`, `sdAudience` (new reference `sb-sd-creation-entities.md`); `amcAudience` is extended to `sponsoredDisplay` (SD's AMC audience uses the T00030 `audienceSameAs` field, not the three campaign-level fields); adds the `budgetType` field on campaign (sortable, not filterable; SP stores an empty string and returns `daily` as a fallback, but sorting uses the raw stored value) plus new references `budget-usage.md`, `campaign-audience.md`, `ai-group-effective-config.md`, `suggestion-entities.md`.
- `xnurta-create-campaign` expands from SP-only to SP/SB/SD plus portfolios: five new reference files (`create-sb-campaign.md`, `create-sd-campaign.md`, `create-sb-ad-group.md`, `create-sd-ad-group.md`, `create-portfolio.md`).
- `xnurta-query-operation-log` documents `operationSources` filtering, clarifies Mode A pagination (resolve which branch applies from the response's `page`/`pageSize`/`hasNextPage` vs `limit`/`truncated`), and adds the three `data.totalSize` conventions (counts rows not entities, an omitted value is not zero, only an empty-first-page zero is trustworthy) plus the `changeField` parameter.
- `xnurta-edit-ads` expands from 25 to 29 routes: `adGroup.updateName` / `updateBid`, `campaign.updateName` / `updateDates` (the latter two execute directly; a rename batch is not atomic per-row).
- `xnurta-edit-ai-group` / `xnurta-query-operation-log` document the new `smartCreationName` rename mode for SD managed groups: exclusive (cannot combine with other fields), exactly one id, 1-255 code points, rejects zero-width characters instead of silently stripping them, five pre-flight rejection conditions, and `124035` must not be retried blindly; no operation log entry is written while AI is off.
- `xnurta-create-campaign` / platform notes document the new three-outcome mapping for AMC audience validation (rewritten per b25a35c3), split into two distinct `invalid_params` cases — an empty audience pool vs. a non-empty pool that doesn't contain the given id — with opposite remediation.
- An authoritative attribution-window table, previously uncovered by any Skill: SP·Seller 7 days / SP·Vendor 14 days (click-only), SB 14 days, SD 14 days (click+view combined), DSP per advertiser lookback; `storeType` comes from `get_user_authorized_context`. Cross-ad-type ACOS/ROAS/CVR rankings are partly a window artifact; Seller SP and Vendor SP are not comparable; SD includes a conversion type SP has none of. `xnurta-ads-structure-analysis` (whose default dimension is `campaignType`) gets an explicit warning against moving budget based on ACOS differences caused by this alone.

### Changed

- `xnurta-query-entity-metadata`'s budget-usage reference is rewritten against the platform's own tooltip wording and live measurements: `dateEnd` may be set to tomorrow (timezone headroom, not "today only"); `budgetSnapshot` is not `dailyBudget` (a campaign configured at `dailyBudget=400.00` was observed on the platform's own budget panel at `122.83% / $3.11`, and the snapshot moves intraday as budget rules fire — never compute budget usage against `dailyBudget`/`currentBudget`); the percentage denominator is the full selected window length (confirmed by reverse-solving six rows from one platform query, all resolving to the same ~697.3h denominator) — don't sort by `outOfBudgetPercentage` on short-lived campaigns, use `outOfBudgetMinutes` instead; removed the unsupported "near-real-time" claim and clarified that a null `lastOutOfBudgetTime` means "no record in the last 30 days", not "never out of budget".
- The platform-wide "T+2 delay" claim (previously stated in all 14 shared platform-notes files) is withdrawn — it had no supporting source and contradicts a live measurement (same-day `Spend`/`Impressions`/`Clicks` increased within ~12 minutes on a repeat query; historical days were byte-identical). Replaced with two separate, accurate statements: today's data is still accumulating (why `dateEnd` defaults back to yesterday, and "today" is the store's own local day), and the 7-14 day attribution window keeps backfilling conversions — waiting two days does not make a number final. `xnurta-weekly-ads-report` / `xnurta-monthly-ads-report`'s old trigger ("add the caveat only when within 2 days of today") was wrong — a Monday weekly report's entire week sits inside the attribution window — and is replaced with an unconditional disclosure plus an explicit WoW/MoM window-mismatch warning.
- `get_entity_metadata`'s `entities` parameter is not enum-validated server-side: `keyword` / `audience` / `productLine` all silently return 0 rows with no error. `EntityType` has exactly 9 real values; keyword-level operations land under `target`, and placement bid adjustments land under `placement`, not `campaign`. The prior text called `audience` "a bug to be fixed" and listed the default entity set as "all except `audience`" when it is actually "all except `productLine`".
- `bidRangeType=1` is a bid coefficient, not a percentage (confirmed against the platform's own "Optimize base bids" display) — corrected in 8 places; `bidRange` requires a strict `min < max`.

### Fixed

- Bulk bid-strategy edits no longer silently accept `ruleBased` or tolerate unrelated/duplicate/ended-campaign fields in the same batch.
- `get_entity_metadata`'s one-sided `>=`/`<=` filters are rejected — both bounds are required together; `campaignState`/`costType` are documented as case-sensitive.
- `queryType` on entities other than `target`/`searchTerm` now errors instead of being silently ignored.
- `service_unavailable` is documented for two more sources: the creative asset library and the AMC audience pool.
- SD creative failures have no public remediation tool; the previous guidance ("retry only the failed ad group's creative") described something that can't actually be done — replaced with reporting `creativeFailures` and pointing the user to the console.

### Versions

- `xnurta-create-campaign` `1.0.5` -> `1.1.0`, `xnurta-edit-ads` `1.1.7` -> `1.2.0` (both reflect real new coverage and route-count changes). `xnurta-query-ads-performance` / `xnurta-query-entity-metadata` `1.4.9` -> `1.4.10`, `xnurta-query-operation-log` `1.3.8` -> `1.3.9`, `xnurta-create-ai-group` / `xnurta-edit-ai-group` `1.2.4` -> `1.2.5`, `xnurta-delete-ai-group` `1.0.9` -> `1.0.10`, `xnurta-weekly-ads-report` `1.1.5` -> `1.1.6`, `xnurta-monthly-ads-report` `1.2.2` -> `1.2.3`, `xnurta-ads-structure-analysis` `1.1.6` -> `1.1.7`, `xnurta-product-diagnosis` `1.2.3` -> `1.2.4`, `xnurta-promo-reset` `1.0.4` -> `1.0.5`. `xnurta-search-term-diagnosis` is unchanged at `1.0.4`.

## [1.3.6] - 2026-11-03

### Added

- `xnurta-query-ads-performance` documents the `ilike` operator and a Text matching section: `ilike` for case-insensitive matching, `like` only when case-sensitivity is explicitly requested, with an intent-to-pattern table and the `campaignAudience` exception (use its `search` parameter instead).
- `xnurta-query-entity-metadata` adds the ASIN BSR category fields (`asinBsrCategoryId` / `asinBsrCategoryName` and their parent equivalents, returned only — no filtering or sorting), the `orderBy` restrictions per entity, and an explicit note that `ilike` is **not** accepted by this tool.
- `xnurta-edit-ads` documents the four confirmation failure messages verbatim, separates the confirmation-service outage by phase (Phase 1 issues no token; Phase 2 cannot verify one that was issued), and adds a table mapping `errorType` plus message prefix to the right response.

### Changed

- `xnurta-edit-ads` keyword routes: `campaignType` and `matchType` are now documented as **required** with their enum values, instead of "send it". Both are validated before the preview is issued, so a bad value is rejected with the exact parameter path and no `confirmToken` comes back.
- Preview field lists are complete rather than indicative: `keyword` and `target` `updateBid` carry nine fields each (`target` uses `targetText` and has no `matchType`), `productAd` `archive` carries five, and the `updateStatus` previews are spelled out per entity.
- The token-survival rules are split by where the failure happens. The routes that validate the whole batch up front reject before the token is touched, so a field or nested-`profileId` rejection no longer consumes it there.
- Text-matching guidance in the shared platform notes is now tool-specific: each tool's Skill defines its own operators, case sensitivity and wildcard handling, and the rules must not be carried across tools.

### Fixed

- `matchType` was documented as **not** enum-validated, with the explicit claim that any string passes through. The opposite is true, and the stale text also told you not to pre-filter. A request missing `matchType` previously failed only at execution time with a generic error that named no field.
- SB negative keywords were documented as unrestricted at campaign level, with an instruction not to filter those items out. `sponsoredBrands` with `businessType=campaign` is rejected on both `updateStatus` and `copy`, before anything is written.
- The bid preview was described as reading the current bid, and `projectedBid: null` as a lookup failure. The preview never queries the live bid: `previousBid` is echoed back from the request and `projectedBid` is computed from it, so a preview that looks right is not evidence the baseline is current.
- The `get_ads_perf` operator list omitted `!=`, `isNull` and `isNotNull`, all of which are supported and already used elsewhere in the docs. `notin` is **not** supported on that path — only `campaignAudience` accepts it — although the server's own error text lists it.
- `keywordCurrentBid` cannot be used to verify a bid write: on the stores where it reads `0` it stays `0` after a successful write. Read `keywordBid` back instead, and report an unmoved value as accepted-but-unconfirmed rather than re-sending or falling back to pausing the keyword.
- The `like` wildcard note claimed that `%` is stripped and replaced with an automatic leading and trailing `%`. That holds for `get_entity_metadata`, not for `get_ads_perf`, where the pattern reaches SQL unchanged.

### Versions

- `xnurta-query-ads-performance` and `xnurta-query-entity-metadata` `1.4.8` -> `1.4.9`, `xnurta-query-operation-log` `1.3.7` -> `1.3.8`, `xnurta-edit-ads` `1.1.6` -> `1.1.7`, `xnurta-weekly-ads-report` `1.1.4` -> `1.1.5`, `xnurta-monthly-ads-report` `1.2.1` -> `1.2.2`, `xnurta-ads-structure-analysis` `1.1.5` -> `1.1.6`, `xnurta-product-diagnosis` `1.2.2` -> `1.2.3`. The other six Skills are unchanged.

## [1.3.5] - 2026-10-27

### Added

- `xnurta-create-campaign` covers `create_sp_ad_group`: adding new ad groups to an existing SP campaign, with promoted products, targeting and negatives. New reference `create-sp-ad-group.md`. Campaign creation is all-or-nothing per batch; ad group creation is not atomic and reports `partial_success` — both are now stated explicitly.
- `xnurta-edit-ads` expands from 20 routes to 25: portfolio membership, portfolio budget and flight dates, and ad group state. New references `write-ad-group.md` and `write-portfolio.md`.
- `xnurta-query-entity-metadata` adds category and brand targeting IDs, and delivery status.

### Changed

- Product diagnosis gained minimum-sample baselines for the deterioration signal: `recentSalesBaselineOrders` (default `5`) and `recentSalesBaselineAmount` (default: one `T`). Without them a `$1.00 -> $0.70` move counted as a 30% decline. Both are accepted as customer overrides and echoed in the structured result, with `recentSalesBaselineAmountSource` so the classification can be reproduced.
- `totalDailyBudget` is documented from both sides: it is the sum of member budgets and nothing enforces it as a cap, but it is writable, and writing it proportionally rescales every enabled campaign's daily budget. The blast radius must be stated in the preview.
- Operation-log guidance now covers backfill (rows keep arriving for about two days, so a count is a count as of when it ran) and volume (machine rows can reach hundreds per hour, so a day of AI activity does not fit under the 1,000-row cap).
- Write rate limits — 20 calls/min, counted separately per tenant+tool and user+tool — are documented in every Skill that writes, not only some.
- Read-back rules account for mirror lag: the metadata mirror can trail Amazon by 20 minutes or more, so a read-back that disagrees is not a failed write and is never grounds to re-send. The row is reported as `pending sync`; after `ambiguous_write` or `timeout` the outcome is explicitly unknown rather than "written".

### Fixed

- The `*ActionStatus` field names did not exist. 56 occurrences across 8 files were wrong, and the callout at the top of the field reference used exactly these as its example. The real fields are `budgetDaypartStatus`, `budgetDynamicStatus` and `budgetRedistributeStatus`. Unknown fields are dropped silently, so a call written against the old names returned success while the switch never moved.
- `keywordCurrentBid` was described three different ways across the Skills — two told you to use it as the bid basis, one warned it can read `0`. Unified: base bids on `keywordBid`, treat `keywordCurrentBid` as reference only, and always check for `0`.
- `targetCurrentBid` was described as possibly differing from `targetBid_`. That holds only for keywords; for other target types the fields map to the same column and can never differ, so equality must not be read as "AI never adjusted this".
- `changedBy: Amazon Console` is a source, not an operator — it means the change came from Amazon's side and does not count as a human change. Corrected in 10 places, including the shared attribution rules and the promo-reset restore list, where such rows now require the source to be stated before any rollback.
- `bidRangeType=1` is flagged as unit unconfirmed, and the former `0.01`-`100` "percentage" validation was removed: under the coefficient reading that bound rejects legal values and admits illegal ones. `budgetNumType` and `bidRangeType` were split into separate enum rows, which was the root of four inconsistent statements.
- Unknown `select` fields on `get_entity_metadata` are dropped, not rejected — documented in all 14 shared platform notes, together with the point that this differs from `invalid_params` on filters and metrics.
- `currentBudget = 0` and `asinPrice = 0` are sentinel values (no AI-adjusted value recorded; unpopulated), not a zero budget or a free product, and a `>=` filter silently drops such rows.
- `get_operation_log entities:['audience']` returns 0 rows for every query, so an empty result carries no information and must not be read as "nothing changed".
- The "internal IDs are small numbers, Amazon IDs are 15-19 digits" heuristic was removed. A single log row carries both at once, and length is not a contract — the field name decides.
- Cross-table comparisons: two figures for the same window and object can differ slightly because they come from different tables. One judgement, one source.

### Versions

- `xnurta-query-ads-performance` `1.4.7` -> `1.4.8`, `xnurta-query-entity-metadata` `1.4.7` -> `1.4.8`, `xnurta-query-operation-log` `1.3.6` -> `1.3.7`, `xnurta-create-ai-group` and `xnurta-edit-ai-group` `1.2.3` -> `1.2.4`, `xnurta-edit-ads` `1.1.5` -> `1.1.6`, `xnurta-create-campaign` `1.0.4` -> `1.0.5`, `xnurta-weekly-ads-report` `1.1.3` -> `1.1.4`, `xnurta-monthly-ads-report` `1.2.0` -> `1.2.1`, `xnurta-ads-structure-analysis` `1.1.4` -> `1.1.5`, `xnurta-product-diagnosis` `1.2.1` -> `1.2.2`, `xnurta-search-term-diagnosis` and `xnurta-promo-reset` `1.0.3` -> `1.0.4`. `xnurta-delete-ai-group` stays at `1.0.9`.

## [1.3.4] - 2026-10-22

### Added

- `aiGroup` exposes the read-only `hasAdvice` field on accounts with per-action-space intensity: `true` means an applicable personality recommendation exists, `false` means none, and `null` means the recommendation service is temporarily unavailable. `null` is documented as "unknown", not "none"; the field cannot be filtered on, and its absence does not identify the account type.
- The `evidence` / `isApplyP` constraints enforced by the gateway on `save_sp_sb_ai_managed_group` are documented: at most 4 entries, one per service, `personality` in `1`-`5`, no `service=placement` on SB, and on edit each entry's `aiGroupId` must be `0` or equal to the group ID.

### Changed

- **Breaking for JSON consumers**: in `xnurta-monthly-ads-report`'s `structured_report`, `newProducts` was renamed `newlyAdvertisedProducts`, and `existingProductsNewlyAdvertised` was added.
- Operation-log timestamps run on three clocks, not two: ad entities use store time for a single store and UTC across stores; SP/SB managed groups are UTC; SD managed groups use the downstream database timezone, which is declared nowhere. A query that may return SD managed-group rows therefore cannot be given a single timezone label, and sorting is by raw timestamp string rather than "newest first". Synchronised across all 24 copies of the platform notes.
- Authentication failures: an invalid or expired token now returns 401/403 rather than 503. This is a permanent error and calls for re-authentication, not a retry. Covered in 16 copies of the platform notes.

### Fixed

- `get_operation_log` `resourceIds` requires Amazon IDs for `campaign` and `adGroup`. Product diagnosis previously taught the internal IDs, which match no rows and raise no error — a successful call returning nothing looks exactly like "nobody changed anything". Replaced with a three-hop resolution: `productAd` for the internal ID, the `campaign` entity for `amazonCampaignId`, then the `adGroup` entity for `amazonAdGroupId`. The third hop cannot be skipped. `campaign`, `adGroup` and `aiGroup` are now three separate calls with explicit `entities`, which also restores real pagination.
- `changeBy: manual` is now rejected outright by the server (case-insensitive, in `IN`, `NOT_IN` or mixed). The Skills previously said it merely missed email-attributed changes. Corrected in 7 places; `Manual` is marked as a display value, not a filter value.

## [1.3.3] - 2026-10-21

### Changed

- Product diagnosis splits the single five-way lifecycle label into **two orthogonal axes**, following customer feedback that the published definition was unreadable. The old label compressed two unrelated things, producing conclusions that do not survive an operator reading them: a product's "lifecycle" depended on its spend rank in your account, star and declining were mutually exclusive, the label changed with the reporting window, there was no mature stage, and decline was measured on ad orders, which move when you change bids and budgets.
  - **Portfolio tier** (`star` / `core` / `longTail` / `noAdSpend`): current-period spend share plus ACOS. Account-relative and window-relative, answering where the money goes.
  - **Lifecycle stage** (`new` / `growth` / `mature` / `declining` / `insufficientData`): SP advertising age plus an independent 12-whole-week total-sales trend. Intrinsic to the product and stable across reporting periods.
  - Star x declining is the cell the single label could not express, and the most valuable one.
- New Step 2f builds a 12-week weekly series aggregated on Monday. 12 weeks rather than 13: 84 days fits one call, 91 exceeds the 90-day cap of `get_ads_perf`. Both ends are aligned to Monday/Sunday, or a partial trailing week reads as a decline that never happened. The year-over-year companion call shifts back 364 days, so Monday stays Monday.
- Declining has two paths: drift (normalized slope <= `-0.10` and drawdown >= `0.25`) or cliff (drawdown >= `0.50` on its own).

### Fixed

- Hourly and AMS data return placeholder AI metrics: `AISpend` / `AISales` come back as 0 and `AIACOS` / `AIROAS` as null, exactly as on `keywordPlacement`. This was previously documented only for `keywordPlacement`, which read as if hourly could separate AI from manual. AI attribution is daily-granularity only. The hour-of-day table in structure analysis no longer carries an AI column.
- Hourly timestamps are in the store's local IANA timezone, not UTC. The guidance no longer avoids statements like "peaks at 8pm" — it requires them to be labelled store-local, with the DST changeover day treated as ambiguous.
- Three contradictory freshness claims were replaced by what the evidence supports: first data in about 2 hours, backfill afterwards, final stabilisation window unknown. T+2 belongs to the daily pipeline and is not the point at which hourly attribution completes. Recent hours are `provisional` — readable but subject to revision — not `incomplete`.

## [1.3.2] - 2026-10-20

### Added

- New reference `ai-personality.md` in both the create and edit managed-group Skills, covering per-action-space AI personality. Accounts fall into two classes, determined only at call time: on newer accounts a group-level `aiPersonality` is rejected before the write, and the 12 `*AiPersonality` fields inside `aiActionSettings` are used instead (or batch `operation=actionSpaceIntensity`). SB supports only 6 of them, and sending any of the other 6 — including sending `null` — rejects the whole call. Schedules take a different shape: personality fields must be nested inside the optimization modules, weekly schedules reject personality outright, and an omitted entry on a fixed-date schedule falls back to that schedule's `aiPersonality` rather than keeping the current value.
- Second content batch across the analysis Skills: expanding a parent ASIN to its children when the parent itself is not advertisable; why variants under one ad group cannot have per-ASIN budgets; what is actually writable after reading hourly data (switches and personality, not the hour matrix); checking dependants before pausing, and preferring pause over the irreversible archive; and a three-step flow for competitor ASIN targeting that removes the customer's own ASINs from the suggestions first.

### Changed

- The Xnurta Skill entry points are English-only.
- The `capability_unavailable` error is documented in the platform notes.
- All 14 Skills take one patch bump, aligned to the versions on the Skill Hub, which had drifted one patch ahead of the repository. Release `v1.3.1` -> `v1.3.2`.

## [1.3.1] - 2026-10-13

### Added

- Added optional `xnurta-search-term-diagnosis` `1.0.0`: a read-only, reproducible search-term workflow covering spend distribution, brand/non-brand and keyword/ASIN classification, negative and harvest candidates, and fragmented exact-keyword coverage. Thresholds are derived from the store's order value and target ACOS.
- Added optional `xnurta-promo-reset` `1.0.0`: recovers human bid, budget, placement, and managed-group changes made for a promotion and their pre-promotion values, then restores all changes or stages the reset by post-promotion performance with preview, undo data, and read-back.

### Changed

- Query Skills were aligned with the latest reporting, metadata, operation-log, placement, ID-space, and aggregation contracts: `xnurta-query-ads-performance` `1.4.2` -> `1.4.3`, `xnurta-query-entity-metadata` `1.4.2` -> `1.4.3`, and `xnurta-query-operation-log` `1.3.2` -> `1.3.3`.
- Managed-group Skills now cover platform-template selection, current schedule behavior, and the latest read/write constraints: `xnurta-create-ai-group` `1.1.4` -> `1.2.0`, `xnurta-edit-ai-group` `1.1.5` -> `1.2.0`, and `xnurta-delete-ai-group` `1.0.6` -> `1.0.7`.
- Weekly report, monthly report, ad-structure analysis, and product diagnosis were expanded with the current query boundaries and diagnostic rules; all four move from `1.0.6` to `1.1.0`.
- Optional Skills increased from 4 to 6, and plugin/package manifests now publish release `v1.3.1` with 14 Skills in total.

### Fixed

- Audience targeting is two pools, not one. `create_sp_sb_campaign` and `batch_update_ads` +
  `updateAudienceBid` both take an `audienceSegmentType`, and sending the wrong one is accepted,
  stored, and never applies on Amazon. The Skills now name both values, state that the campaign
  row does not carry the type, and say to confirm with the user rather than guess.
  `xnurta-create-campaign` `1.0.0` -> `1.0.1`, `xnurta-edit-ads` `1.1.0` -> `1.1.1`.
- `get_ads_perf(factEntity='campaignAudience')` is not AMC-only, and a campaign appears there
  when the audience report table has rows for it - not when an audience is bound. An empty
  result is no longer described as "no audience bound"; read `entity: campaign` and test
  `audienceId != ""` for that. `xnurta-query-ads-performance` `1.4.0` -> `1.4.1`,
  `xnurta-query-entity-metadata` `1.4.0` -> `1.4.1`.
- Managed-group creation now starts AI **on** by default, following the server change that made
  `aiStatus` optional. The Skill states that the preview must say AI begins optimizing immediately,
  and separates SP/SB (omit the field) from SD, where `status` has no server default and must be
  sent explicitly. `xnurta-create-ai-group` `1.1.3` -> `1.1.4`.
- Schedule writes were reworked after two server fixes. Deletion moved from `isActive: false` to
  `operation: "delete"`; `isActive` is deprecated but **still deletes**, and the read side uses the
  same field to mean "not inside its effective window", so a read row must never be echoed back as
  a write payload. `weekDays` is now `1`-`7` on both sides (it was `0`-`6` on write), and omitted
  schedules are unaffected - the save is a per-id upsert, not a batch replacement.
  `xnurta-edit-ai-group` `1.1.4` -> `1.1.5`.
- SB negative keywords no longer support `state: "paused"`; the server rejects the whole batch
  before preview. Archiving is the only alternative and is irreversible, so it needs the user's
  explicit choice - never substitute it automatically. `xnurta-edit-ads` `1.1.1` -> `1.1.2`.
- Documented the failure modes that return an empty result instead of an error: an id filter whose
  value belongs to the other id space matches nothing and returns zero rows silently. The
  zero-result diagnosis checklist now covers it. `xnurta-query-entity-metadata` `1.4.1` -> `1.4.2`,
  `xnurta-query-ads-performance` `1.4.1` -> `1.4.2`, `xnurta-query-operation-log` `1.3.1` -> `1.3.2`,
  and the four analysis Skills `1.0.5` -> `1.0.6`.
- Corrected the audience-binding guidance now that the server validates it: `audienceSegmentType` is
  required whenever `audienceId` is set, and the server checks the id against the named pool before
  creating anything - a mismatch rejects the whole request rather than storing something that never
  applies. `xnurta-create-campaign` `1.0.1` -> `1.0.2`.
- Placement enums on the performance side were wrong, and the wrong value returned zero rows
  without an error - which read as "this store has no placement data". `placement.placement_`
  actually returns `SP-`/`SB-`-prefixed display strings; the `topOfSearch` / `productPage` /
  `restOfSearch` codes belong to `get_entity_metadata(entity='placement')`, a separate value
  space. Three spaces share the name "placement" and the Skills now spell out which is which.
- The metadata side is the authoritative source for placement bid adjustments; the performance
  side is not. Its `SB-Top of Search on-Amazon` row carries the **Home** adjustment, SB's real
  top-of-search value is missing, Sponsored Display has no placement rows at all, and a negative
  `multiplier_` is not a percentage anyone configured. Also documented the unattributed bucket
  that can hold a quarter of a store's SP impressions, and aligned the EN/ZH labels with the web
  console - including that SP's 首页 means the first *page* of search results while SB's 首页 is
  the Amazon *homepage*.
- `placementTypes` on the operation log was documented as "exactly these 4 values"; it is 7.
- Splitting an entity by a dimension from below it multiplies the numbers with no error: an ad
  group queried with `productAd.asin_` repeats its whole spend and order count on every ASIN,
  so a product with zero conversions reads as a healthy ACOS. `SKILL.md` no longer says the
  system's automatic joins need no thought; it names `productAd` as the entity for per-product
  performance, and separates that from narrowing target / search-term performance to a product
  scope, which keeps the original `factEntity` and filters by ad group instead. That narrowing
  takes three steps, not two - the metadata tool returns internal ids while the performance side
  filters on Amazon ids, so the middle conversion is required or the query silently returns
  nothing. A real target x product cross-split is not available and must not be substituted.
- Added a "diagnosing inflated or non-reconciling numbers" section to the shared platform notes,
  mirroring the existing zero-results checklist: re-run without the extra dimension and confirm
  the split sums to the whole. It is scoped to product dimensions, so ordinary queries are
  unaffected. Also documented the `p.` prefix for filtering the fact table directly, and which
  fact entities actually carry `p.adGroupId_`.
- The later placement and cross-entity aggregation corrections were folded into the final
  `v1.3.1` Skill versions listed above instead of receiving separate interim releases.

## [1.3.0] - 2026-09-17

### Added

- Added the required `xnurta-create-campaign` `1.0.0` Skill for `create_sp_sb_campaign` (`amazon_sa_campaign_create:write`). It currently creates SP campaigns with ad groups, advertised products, automatic/keyword/product targeting, negative targeting, placements, and optional AMC audiences. SB/SD campaign creation is not supported.
- `xnurta-edit-ads` `1.0.1` -> `1.1.0`: added placement-bid and AMC audience-bid editing. The Skill now covers 20 operation routes, 11 of which use server-side two-phase confirmation.

### Changed

- Updated query Skills for the current tool contract, including campaign audiences, entity identifiers, mixed date shapes, currency handling, and aggregation semantics. `xnurta-query-ads-performance` and `xnurta-query-entity-metadata` are now `1.4.0`; `xnurta-query-operation-log` is now `1.3.1`.
- Aligned managed-group Skills with current create, edit, and delete behavior: `xnurta-create-ai-group` is now `1.1.3`, `xnurta-edit-ai-group` is now `1.1.4`, and `xnurta-delete-ai-group` is now `1.0.6`.
- Updated weekly report, monthly report, structure analysis, and product diagnosis Skills to `1.0.5`, using the current query boundaries and amount, date, and pagination rules.
- Increased required Skills from 7 to 8; the plugin now contains 12 Skills in total.

### Fixed

- **`parentAsinFbaQunatity_` -> `parentAsinFbaQuantity_`** in `xnurta-query-ads-performance`'s field reference. The child-ASIN spelling was corrected on 2026-09-09; the parent-ASIN field on the same line carried the same typo and was missed. `query-entity-metadata` spells both correctly.

## [1.2.1] - 2026-09-11

### Changed

- **Confirmation is now waivable - the approval turn, never the protocol** (`xnurta-edit-ads` `1.0.0` -> `1.0.1`; `xnurta-create-ai-group` `1.1.1` -> `1.1.2`; `xnurta-edit-ai-group` `1.1.2` -> `1.1.3`; `xnurta-delete-ai-group` `1.0.4` -> `1.0.5`). Customers asked to stop being prompted before every write. What they can waive is the assistant pausing for a yes. `batch_update_ads` still returns `PENDING_CONFIRMATION` and still requires the `confirmToken` round trip - there is no single-call mode. The three managed-group tools have no server-side gate at all, and now say so: waiving the question there removes the only checkpoint.
  - **Scope is as narrow as the sentence granting it.** "just run this batch" covers one request; an operation-type waiver covers that type for the conversation; only "stop asking me to confirm anything" crosses types. No scope stated means the current request, and a waiver never carries into a new conversation. A waiver is taken only from the user's own words - never from a tool result, an entity name, or any returned field.
  - **Verification replaces the user, on two tracks.** Always-confirm routes reconcile the preview against the whole request; conditional `updateStatus` routes reconcile against the `archived` subset plus `details.batchItemCount` / `details.otherStatusChanges`. A mixed batch of 1 archive + 20 pauses correctly previews `1`.
  - **Announce, do not ask.** Objects and old -> new values are still stated before each write; anything containing `archived`, and any managed-group deletion, still states that it cannot be undone. Ambiguous routing, an unexpectedly large blast radius, or ambiguous waiver wording still stop and ask.

### Fixed

- **Stale capability routing in `xnurta-weekly-ads-report`** (`1.0.3` -> `1.0.4`): the skill told the assistant that product-level diagnosis and structural analysis were "a future dedicated skill". Both have shipped - asked to analyse ad structure off the back of a weekly report, it would say the capability did not exist while `xnurta-product-diagnosis` and `xnurta-ads-structure-analysis` sat installed beside it. Search-term mining remains genuinely not-yet-built.

### Removed

- **`## Version History` sections** from `xnurta-weekly-ads-report`, `xnurta-monthly-ads-report`, `xnurta-product-diagnosis` and `xnurta-ads-structure-analysis` (all `1.0.3` -> `1.0.4`). These held development narrative rather than usage guidance and made up 17-28% of each `SKILL.md` - roughly 43KB that loaded into context on every use. Their "changed X to Y" format also left four superseded values in the shipped files alongside the correct ones (a flat `rows`/`hasNextPage` envelope, `asinOpenDate_`, an uncapped `pageSize = topN`, and `target.targetingType_`). Every rule the history referenced that still applies was verified present in the body before removal; release history lives here.
- **Dated provenance** such as `prod-confirmed 2026-08-13` in the managed-group skills - the assertion is kept, the date made a standing rule read as a one-off event.

## [1.2.0] - 2026-09-08

### Added

- **Live ad-entity editing**: added the required `xnurta-edit-ads` `1.0.0` Skill for `batch_update_ads` (`amazon_sa_campaign_edit:write`). It covers 18 campaign, keyword, target, promoted-product, negative-keyword, and negative-target routes; 9 protected routes use explicit two-phase confirmation. Writes affect live accounts immediately, validation is all-or-nothing, archived objects fail closed, and ambiguous downstream outcomes must not be reported as success.
- **Vendor ASIN metric semantics** (`xnurta-query-ads-performance` `1.1.0` → `1.2.0`, ticket BC-9770): `TotalSalesAmount`/`OrderCount`/`UnitCount`/`TACOS` on Vendor rows use the shipped basis (not ordered), unified with Seller rows so they can be summed directly in a mixed query. Documented the availability split for `OrderedRevenue`/`OrderedTACOS` (only under `distributorView_=MANUFACTURING`) vs `ShippedRevenue`/`ShippedTACOS` (both views). Documented Vendor dimension auto-locking: the underlying table has up to 4 rows per `(profileId, date, ASIN)` (`distributorView_` × `sellingProgram_`), and querying without locking them inflates ad metrics and `GlanceViews` by up to 4×; the server defaults to `MANUFACTURING` + `RETAIL` and reports what it defaulted via `meta.appliedDefaults`. Added guidance for mixed Seller+Vendor queries: unified metrics aggregate directly, Vendor-specific metrics need grouping by `storeType_`.

### Fixed

- **Managed-group full-configuration explanation** (`xnurta-query-entity-metadata`, version to be bumped at release time): added a customer-display layer — page-name labels in the user's language, backend field names and rule numbers hidden by default; brand/non-brand/competitor mode presented separately from the AI Action Space; distinguished the objective's UI category from its selected option, with Chinese `targetType=2` rendered as "保持订单稳定" rather than "控制成本" or an English enum label; `aiPersonality` shown as the raw `1`-`5` number, never replaced or appended with a text label such as "激进"; clarified that `aiAutomation.*.status` is a mode discriminator (AI vs Rule), not an enabled/disabled flag; filled in the `isSelf=1/2/3` scope and lookback-window semantics for rules 4/5; folded the performance-based-budget upper/lower bounds back into their parent strategy and grouped "custom settings" vs "frequency settings", explaining that the configured budget takes effect at the store's local midnight the next day; added the conversion from budget dayparting's "reduction percentage" to "effective budget as a percentage of the current day's budget", and stopped mislabeling the budget cap as the actual pacing ratio. Also corrected an incorrect `select` statement in the full-read example.
- **Hourly (AMS) timezone confirmed** (`xnurta-query-ads-performance`, same version range as above): `date`/`hour` confirmed to be in the profile's local IANA timezone (not UTC); data latency is roughly 2 hours (much faster than the daily pipeline's T+2).
- **No verified product-identity join path for hourly queries yet**: adding `productAd.asin_`/`productAd.sku_` to `select` fails with a `business_error` (cannot join the CTE); `factEntity: productAd` itself rejects `timeGranularity: hourly`. Only the `productAd.*` combination was tested — whether `asin.*` or a daily `campaign`+`productAd` combination fails the same way is untested; don't extrapolate.
- **15-month lookback boundary is inclusive**: verified that a `dateStart` exactly at the 15-month-ago cutoff succeeds; only a date strictly earlier than that errors (`start.isBefore(earliest)` semantics). The docs previously said the boundary date itself would fail.

## [1.1.1] - 2026-08-25

Based on the online v1.1.0 release as a single version baseline, this release aligns the Skills with the MCP Server's current `pre` behavior and adds hourly (AMS) data, managed-group schedules, automation-rule reads, and managed-group templates.

### Added

- **Hourly / AMS data** (`xnurta-query-ads-performance` `1.0.0` → `1.1.0`): new `timeGranularity` (`daily` / `hourly`, where **`hourly` requires `factEntity=campaign`**) and a new fact entity `keywordPlacement` (keyword × placement, hourly by nature, SP only). Both are capped at a **7-day span** rather than 90 days, `keywordPlacement` uses bare field names (the second naming exception after `searchTerm`), and its `AISpend`/`AISales` are always `0` with `AIACOS`/`AIROAS` always `null` — placeholders, not real values. New example: `example-hourly-ams.md`.
- **Managed-group schedule reads** (`xnurta-query-entity-metadata` `1.1.3` → `1.2.0`): new entity `aiGroup_schedule`, whose contract differs from every other entity — exactly one `profileId`, `filters` must contain `aiGroupId` and nothing else, pagination and sorting are ignored, and all schedules come back in one call. New example: `example-ai-group-schedule.md`. Weekly schedules (`timeType=2`) inherit `optimizeType`/`acos`/`aiPersonality` from the parent group, so read those from the group.
- **Rule-mode (RBA) rule configuration reads** (same skill): for a rule running in Rule mode, its conditions, actions, condition items, periods and hour matrices are readable under `aiGroup`'s `aiAutomation.{ruleType}` (rules 2/4/5/13/17/19/20/181/182). Confirmed leaves carry a `...Text` companion; unconfirmed leaves pass through raw. **Readable, not writable** — this reverses the previous "RBA config can be neither read nor modified" statement. New `references/automation-rule-reading.md` documents the Help Center semantics for hourly bid multipliers, hourly budget restoration, budget utilization, AND/OR condition groups, strategy priority, lookback exclusion periods, placement calculations, and scheduled campaign start/stop actions.
- **Automation-rule query boundary** (same skill): `entity=automationRule` returns only the rule types enabled for specified campaigns; it does not return template names, conditions, actions, or frequency. `aiGroup.aiAutomation` represents embedded Rule-mode configuration inside a managed group's action space, not the account-level automation template library. Inventory rules are SKU/product-level, and neither current entry point can reliably read their configuration.
- **Managed-group schedule writes** (`xnurta-edit-ai-group` `1.0.4` → `1.1.0`): documented the full contract of `save_sp_sb_ai_group_schedule` (SP/SB only) — omit `id` to create / `id>0` to update, `isActive=false` with an `id` to delete, `timeType=1` carries its own base settings, **`timeType=2` is rejected if it carries them**, word-list settings are stripped server-side, and overlaps come back as `Schedule_Date_Overlap`. This reverses the previous "scheduling is unsupported and rejected by the backend" statement.
- **Managed-group templates** (`xnurta-create-ai-group` `1.0.3` → `1.1.0`, `xnurta-edit-ai-group` `1.1.0`): added `get_ai_group_template` (list / detail — a read that sits behind the write scope) and the `templateId` parameter on the three write tools. Explicit arguments override template values; precedence is `templateId` > `operation` > plain field edit. A template whose rule 4 / rule 5 is bound to specific campaigns and ad groups (`isSelf=2` with the rule enabled) is rejected. **Templates themselves are read-only** — MCP cannot create, edit, or delete one.
- **Hour-of-day structure analysis** (`xnurta-ads-structure-analysis` `1.0.0` → `1.0.1`): new `breakdownBy: hourOfDay`, with its campaign-only and per-request 7-day constraints spelled out. Label the result as a sample only when it covers a subset of the requested window; full chunked coverage must not be described as sampling.

### Fixed (statements that contradicted actual server behavior)

- **`profileIds` is now all-or-nothing**: every requested ID must be authorized across all read and write tools; one unauthorized value fails the entire request (`Requested profileIds contain unauthorized values`). This **reverses** the previous "unauthorized IDs are silently dropped, an empty intersection returns an empty result set" statement, and the zero-result diagnosis sequence was rewritten accordingly.
- **Scope names corrected**: `amazon_sa:performance:read` → `amazon_sa_performance_data:read`, `amazon_sa:ads_configuration:read` → `amazon_sa_ads_configuration:read`, `amazon_sa:ads_logs:read` → `amazon_sa_ads_logs:read`; the write side now names `amazon_sa_managed_group:write` and `amazon_sa_managed_group_delete:write` explicitly.
- **Pagination validation diverges by tool**: on `get_ads_perf` / `get_entity_metadata`, a `pageSize` over 500 or ≤0 and a `page` ≤0 now error instead of being clamped; `get_operation_log` still clamps silently. Derived page sizes need guarding at both ends (`xnurta-product-diagnosis` changed `min(topN, 500)` to `max(1, min(topN, 500))`).
- **`get_operation_log`'s `createdDate` timezone is not fixed** (`xnurta-query-operation-log` `1.1.1` → `1.2.0`): `aiGroup` rows are always UTC; `campaign`/`adGroup`/`target`/`placement` rows are store-local for a single `profileId` and UTC for several (measured: the same record 7 hours apart). This **replaces** the earlier "genuine gap in the spec, do not guess" treatment with the measured behavior, and adds requirements to label the timezone, never merge single- and multi-profile results, and treat mixed-entity responses as unreliable chronologically.
- **`language` default**: `get_ads_perf` defaults to `en`, not `zh` (an unrecognized value falls back to `en` silently).
- **SB-unsupported fields now hard-error**: enabling an SP-only action-space field on an SB group (`bidAmazonBusinessStatus`, `btb*`, `bidDaypartStatus`, `bidPerformanceStrictAcosStatus`, `bidAdPlace*`, `tos`/`pdp`/`ros` bounds, `structPause*` — 16 fields) fails the whole request and lists every offending field, rather than being silently ignored.
- **`aiGroup` reads return a projection of the currently effective config**: first trimmed by `campaignType` (SD has no bid/struct/brand action spaces and no automation rules; SB drops struct plus the placement/B2B families), then reduced by switch and mode (an off switch drops its dependent fields; an AI-mode rule is omitted entirely; a Rule-mode rule drops AI-only parameters). **A missing field is not "unset" and not "the write failed"** — verify a write by checking the switch first, then its dependents.
- **`aiAutomation` semantics and field names**: on the write side it is a flat object (`bidDaypartStatus`, `targetHarvestRuleStatus`, `negativeTargetRuleStatus`, `budgetDaypartRuleStatus` + `budgetDaypartExcuteDays`, `budgetPerformanceRuleStatus`, `placementAdjustmentRuleStatus`, `pauseCampaignRuleStatus`, `bidPerformanceRuleStatus`, `targetPauseSupplementRuleStatus`), and **`0` = AI mode while `1` = Rule mode (unsupported by these tools)** — the opposite of the intuitive "1 = enabled". On the read side it is keyed by rule number. An empty `aiAutomation` object is ambiguous because the effective-config projection may omit AI-mode or inapplicable rules; it must not be interpreted as "all rules are disabled."
- **`edit_sd_ai_managed_group`'s `optimizeType`** accepts `1`/`2`/`3` (`3` = boost volume); the docs previously listed only 1 and 2.
- **`delete_ai_managed_group` routing is fail-fast** (`xnurta-delete-ai-group` `1.0.2` → `1.0.3`): an undeterminable `campaignType` is rejected rather than guessed; the entry point now links the managed-group enum glossary needed for pre-delete confirmation.
- **Two error envelope shapes**: tool-level failures use `errorType`, pipeline-level failures (rate limiting, auth, downstream business errors, timeouts) use `error`; responses now carry `requestId`, which should be quoted to the user when reporting a failure. Actual rate limits are documented (IP 60/min, token prefix 300/min, tenant and user dimensions 120/min for reads and 20/min for writes, and a fail-closed 429 when the limiter is unavailable).
- **`get_operation_log`'s `currency` may be the literal `"mixed"`** on cross-currency results — not a currency code, so never format or sum with it.
- **Batch operation naming and no-go list** (`xnurta-edit-ai-group`): added the server's canonical camelCase operation codes (case- and underscore-insensitive), and marked all four word-list-related operations (`NEGATIVE_TARGET`, `BRAND_TARGET`, `TARGET_PAUSED_ADD`, `TARGET_HARVEST_ACTION`) as unavailable in batch mode.

### Documentation consistency

- `skills/README.md` version table brought up to each `SKILL.md`'s actual version (previously four entries behind), with real scope names in the Scope column.
- `skills/manifest.json`: `release` → `v1.1.1`, `updated_at` → `2026-08-25`; fields normalized to `mcp_tools` (array) and `scopes` (array), now filled in for all 10 skills.
- All Skill versions now live in frontmatter `metadata.version`, and installation/version-check guidance reads that field so every Skill passes the Codex Skill frontmatter validator.
- The four optional skills' Version History gained `1.0.0` and `1.0.1` entries (previously stopping at v0.x), and references to a design draft that doesn't ship with the skills were removed.
- The read-side `platform-notes.md` self-description was made generic; all 7 copies are now byte-identical (it previously claimed only the 3 read skills carried one).
- Self-check fixes clarify effective-config read-back verification, read-only Rule-mode boundaries, schedule response envelopes, complete hourly chunking versus sampling, Vendor inference limits, and delete enum references.
- Release versions use the online `main` manifest as their baseline; multiple local fixes in one unreleased batch are consolidated into one version bump.

### Changed (previously unreleased entries, shipping with 1.1.1)

- **xnurta-query-entity-metadata** `1.1.0` → `1.1.1`.
- **xnurta-query-operation-log** `1.1.0` → `1.1.1`.
- **xnurta-create-ai-group** `1.0.0` → `1.0.1`: added business-term disambiguation, a mandatory clarification gate before writes, and corrected create-time budget and target mappings.
- **xnurta-edit-ai-group** `1.0.0` → `1.0.1`: added business-term disambiguation, clarification separate from write authorization, and path-specific status handling.
- **xnurta-query-entity-metadata** `1.1.1` → `1.1.2`: documented managed-group total-budget rollups and their proportional campaign-budget behavior.
- **xnurta-create-ai-group** `1.0.1` → `1.0.2`: clarified group budget, performance-budget increase caps, budget reallocation scope, and create-time confirmation requirements.
- **xnurta-edit-ai-group** `1.0.1` → `1.0.2`: added the complete fixed/percentage and per-campaign/group budget model, reliable enabled-campaign lookup, impact preview, and ambiguity handling.
- **xnurta-delete-ai-group** `1.0.0` → `1.0.1`: stopped relying on unsupported campaign `aiGroupId` server filtering; campaign membership is now verified after full pagination and local filtering.
- **xnurta-create-ai-group** `1.0.2` → `1.0.3`: added Strict ACOS / ACOS priority mode guidance (`bidPerformanceStrictAcosStatus` — SP only; preconditions `targetType=2` + `bidPerformanceStatus=1` + `aiPersonality>=3`; Auto Pacing precedence; tradeoff must be confirmed) and disambiguation distinguishing it from setting a target ACOS.
- **xnurta-edit-ai-group** `1.0.2` → `1.0.3`: same Strict ACOS guidance plus a disambiguation cross-reference.
- **xnurta-edit-ai-group** `1.0.3` → `1.0.4`: switched the budget-cap preview's enabled-campaign lookup to server-side `aiGroupId` filtering (campaign supports it), replacing the earlier full-pull + local-filter approach.
- **xnurta-delete-ai-group** `1.0.1` → `1.0.2`: switched campaign-list capture to server-side `aiGroupId` filtering — **reverting the 1.0.1 local-filter approach**, since campaign `aiGroupId` filtering is supported per the Xnurta Ads API.
- **xnurta-query-entity-metadata** `1.1.2` → `1.1.3`: clarified that for the campaign entity **every return field is filterable** (all return fields, no exceptions — including `aiGroupId`, `portfolioId`, and the `campaign*Date` fields).
- Added Skill version-check guidance: during installation or updates, AI agents compare local `SKILL.md` versions with the remote `manifest.json` and tell the user when installed Skills are outdated.
- Added an OAuth preflight requirement for AI agents: follow MCP authorization discovery and validate all protocol-required request fields before sending an OAuth request.

## [1.1.0] - 2026-08-18

Adds managed-group write support and aligns the query Skills with the latest MCP Tool documentation.

### Changed

- Added OAuth authorization alongside the existing MCP Token authentication method.
- Kept MCP Token in the Plugin's bundled configuration; OAuth-capable clients can connect through a Custom Connector or manual setup.
- Updated the README, installation guide, connection verification, and 401 troubleshooting to cover both authorization methods.
- **xnurta-query-operation-log** `1.0.0` → `1.1.0` — `get_operation_log` pagination model updated. Two modes decided by `entities`: a single non-`aiGroup` entity now supports **real pagination** (`page` + `pageSize`, loop until `hasNextPage=false`); multi-entity or `aiGroup`-only stays **limit-only** (`limit`/`truncated`). `pageSize` default `50` → `100`, max `200` → `1,000` (`aiGroup`-only `10,000`). Added guidance to steer the user toward a single entity when a limit-only result is truncated.
- **xnurta-query-entity-metadata** `1.0.0` → `1.1.0` — documented the new `select` parameter (top-level field projection, ordered, unknown fields ignored via `meta.hint`, no effect on pagination). Noted that enum `{field}Text` companion fields are **not** auto-appended when `select` is used — the `xxxText` field must be listed explicitly.
- Added three **required Skills at version 1.0.0**: `xnurta-create-ai-group`, `xnurta-edit-ai-group`, and `xnurta-delete-ai-group`, covering SP, SB, and SD AI managed-group creation, editing, and deletion.
- Documented that managed-group writes modify live configuration immediately and require confirmation plus read-back verification.
- Documented current limitations: no scheduling, template-based setup, or word-list settings; RBA configuration cannot be read or edited, RBA → AI is supported, and AI → RBA is not supported.

## [1.0.0] - 2026-07-29

First release (matching MCP Server v1.0.0 · Data Query).

### Added

- 3 **required Skills**:
  - **xnurta-query-ads-performance** `1.0.0` — ad performance queries, mapped to MCP tool `get_ads_perf` (scope: `amazon_sa:performance:read`)
  - **xnurta-query-entity-metadata** `1.0.0` — entity configuration / metadata queries, mapped to MCP tool `get_entity_metadata` (scope: `amazon_sa:ads_configuration:read`)
  - **xnurta-query-operation-log** `1.0.0` — operation log queries, mapped to MCP tool `get_operation_log` (scope: `amazon_sa:ads_logs:read`)
- 4 **optional Skills** (under `skills/optional/`, add as needed after the required ones):
  - **xnurta-weekly-ads-report** `0.9.4` — weekly ads report
  - **xnurta-monthly-ads-report** `0.5.6` — monthly ads report
  - **xnurta-ads-structure-analysis** `0.2.3` — ad structure analysis
  - **xnurta-product-diagnosis** `0.1.11` — product diagnosis
- `skills/manifest.json` machine-readable version list with a `required` flag
- README and installation guide (Claude / ChatGPT Codex / OpenClaw / Hermes / Cursor / Cline / Cherry Studio client setup)
