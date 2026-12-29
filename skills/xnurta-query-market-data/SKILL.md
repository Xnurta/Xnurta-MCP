---
name: xnurta-query-market-data
description: >-
  Query market data outside the store's own ads: SQP / ABA search-term demand,
  own-store share and top-3 clicked ASINs via get_market_search_perf; ABA rank and top-3 of named
  terms without SQP access via get_aba_search_term_rank; brand peer benchmarks
  (P25 / P50 / P75) via get_peer_benchmark; Market Insight share of voice (SOV) and rank on the
  search results page by brand, ASIN or keyword, with report settings and quota, via
  get_market_insight. Use for named-term search volume and share, competitor click candidates,
  whether ACOS / ROAS differs from peers, or who holds the results page.
  SQP / ABA are weekly, benchmarks weekly or monthly, one store per call; Market Insight reads
  reports. It cannot discover unnamed terms or create reports.
  For the store's own ad metrics use xnurta-query-ads-performance;
  for campaign settings use xnurta-query-entity-metadata.
  For targeted SQP diagnosis use xnurta-sqp-insight;
  for performance and peer ranges in one category use xnurta-category-scorecard.
metadata:
  version: 1.2.0
---

# Query Market and Peer Data

Four read tools answering three kinds of questions. All are **outside your own ad data** - none
joins to campaigns. The first three are **single-store and have no daily grain**:
`get_market_search_perf` and `get_aba_search_term_rank` are weekly only; `get_peer_benchmark`
takes `WEEK` (default) or `MONTH`. `get_market_insight` works differently: it reads the tenant's
Market Insight reports by report ID, at the grain each report was scheduled for.

| Tool | Answers | Reference |
|---|---|---|
| `get_market_search_perf` | How big is the demand for a term, how much of it do we get, who else is taking it | [`references/sqp-aba.md`](references/sqp-aba.md) |
| `get_aba_search_term_rank` | What is the ABA rank of named terms and which three ASINs get the clicks, without SQP permission or for a Vendor profile | [`references/sqp-aba.md`](references/sqp-aba.md), "ABA without SQP" |
| `get_peer_benchmark` | Are our numbers good or bad compared with similar brands | [`references/peer-benchmark.md`](references/peer-benchmark.md) |
| `get_market_insight` | Who holds the search results page for a keyword: share of voice (SOV) and rank by brand, ASIN or keyword; report settings and quota | [`references/market-insight.md`](references/market-insight.md) |

Call `get_user_authorized_context` first. The SQP / ABA and benchmark tools take **exactly one** authorized profile; `get_market_insight` has no top-level profile and names a report instead (see its reference). Its response also lists `capabilities` - the tools **this connection can actually see**; a tool missing from that list is unavailable here, so say so instead of calling it and relaying the error. Its `intentRoutes` entries are templates with `<...>` placeholders, not calls to submit as they are - unlike `meta.actions`.
For Benchmark, pass `profileId` as a decimal string (`"4404871489220462"`; a JSON number is rejected). An array of strings is accepted when every entry
is that same authorized ID. Start at `page: 1` with `pageSize` from 1 to 10,000 (default 1,000).
While `meta.hasNextPage` is true, increment only `page` to read the remaining rows.

`get_market_search_perf` and `get_aba_search_term_rank` page differently: each call returns at
most **1,000 rows** (`limit` 1 to 1,000, default 1,000; `offset`, default 0). **The first page is
not the answer.** When `data.hasNextPage` is true - `meta.truncated` is then true as well, and a
note starting with `INCOMPLETE RESULT` sits near the top of the notes - repeat the same call with
`offset` set to `data.nextOffset`, and keep going until `hasNextPage` is false, before you quote a
total, a ranking, a trend or a "top" term. Or narrow the terms and the dates so the result fits
one page. Only `offset` changes between calls. If the note says the query also hit its row cap,
even the last page is not the full result. Details in
[`references/sqp-aba.md`](references/sqp-aba.md), "Paging".

**`get_market_search_perf`, `get_peer_benchmark` and `get_market_insight` sit behind their own
permissions, and none is the ads-performance one.** A token that reads ad performance cannot
necessarily read any of these, so a permission failure here is an authorization gap, not a bad query - name the
missing one instead of retrying. A `service_unavailable` error whose text says to retry the same
request is not a permission failure: repeat the call with the same `offset`. `get_aba_search_term_rank` is the exception: it uses the
ads-performance scope and has no menu permission.

| Tool | Token scope | Menu permission |
|---|---|---|
| `get_market_search_perf` | `sqp:read` | `MCP_tool_SQP_ABA` |
| `get_aba_search_term_rank` | `amazon_sa_performance_data:read` | none |
| `get_peer_benchmark` | `benchmark:read` | `MCP_tool_benchmark` |
| `get_market_insight` | `market_insight:read` | none |

Each of the `sqp:read`, `benchmark:read` and `market_insight:read` scopes unlocks only its own
tool, and a token issued before a scope existed does not have it - it has to be re-authorized.
`get_market_insight` is also absent from a deployment that has no Market Insight service
connected; then no token can reach it, so say Market Insight is not available here.

**In this skill, look for the tool the question needs.** The four tools sit behind four
different scopes, so a connection can see `get_market_insight` without `get_ads_perf`, or the
other way round. The next section says how to check; two points are specific to this skill:

- When the tool is missing from `capabilities`, the required scope may be missing, or the
  feature may be switched off or not connected on this deployment - the list does not say
  which. Name the required scope (table above) without asserting it is the cause, and do what
  the listed tools can do.
- `get_ads_perf` matters here only when the answer also needs the store's own ad performance.

<!-- shared:tool-availability -->
## If the Xnurta MCP tools are not in your tool list

The tools come from the connected Xnurta MCP connector (server key `xnurta-ai-mcp`; a host may show them with a prefix, such as `mcp__xnurta-ai-mcp__get_user_authorized_context`).

1. Check **the tool this task needs**, not another tool standing in for it. Each tool sits behind its own scope, so a token can see some tools and not others: a task that only needs one tool is not blocked by a different tool being absent.
2. If that tool is not in your tool list, search the host's tool index for it **once**. A prefixed name counts as found. Still missing, or a call reports the tool as not found / not available: do not retry with other spellings or prefixes, and do not repeat the search.
3. Then look for `get_user_authorized_context` the same way. It needs no scope, so every connected token sees it:
   - **It is there**: the connector works. Call it and read `capabilities`, the tools this connection can see. If the tool you need is not listed, the token lacks that tool's scope or the feature is switched off: name the missing tool and continue with what you have. If it is listed, your tool list is out of date: ask the user to reload the connector or start a new session. Do not ask the user to reconnect in either case.
   - **It is missing too**: the connector is not connected. **Stop**, and ask the user to disconnect and reconnect the Xnurta MCP connector in their connector settings, then start a new session.
4. Do not work around a missing tool: do not read `mcp.json`, plugin folders or host MCP configuration (files or environment variables), do not write your own HTTP or MCP client, and do not set `Authorization` / Bearer / `MCP-Context` headers yourself. The connector injects the credentials. Do not answer from memory, from earlier sessions or with estimates.
<!-- /shared:tool-availability -->

## Pick the tool from the question, not from the data source

| The user asks about | Source | Tool |
|---|---|---|
| Share of the search results page (share of voice, SOV), page rank, top-of-search SOV | Market Insight: the results page as crawled for a report | `get_market_insight` |
| Search volume; impression, click, add-to-cart and purchase share of a search term | SQP: Amazon's report for the store | `get_market_search_perf` |
| Search frequency rank, the three most-clicked ASINs | ABA | `get_market_search_perf`, or `get_aba_search_term_rank` without SQP |
| Spend, top-of-search impression share (`TopOfSearchIS`) | the store's ad performance | `get_ads_perf` (`xnurta-query-ads-performance`) |
| Peers' ACOS / ROAS range | brand peer benchmark | `get_peer_benchmark` |

**Two pairs sound alike and are different numbers.** Name the source each time, put them side by
side when both are wanted, and never use one in place of the other:

- Market Insight **SOV** and SQP **impression share**. SOV is read off the crawled results page
  and covers every brand on it; impression share is what Amazon reports for the store's own ASINs.
- Market Insight **top-of-search SOV** and the ads **top-of-search impression share**. The first
  is page presence for any brand; the second is a figure Amazon reports for the store's own
  campaigns.

If the source the user needs is unavailable (no report covers the keyword, a missing scope), say
so. Do not answer a share-of-voice question with SQP share, or the other way round.

- "How many people search X" / "what share do we have" / "which terms should we add" /
  "who is taking the clicks" -> `get_market_search_perf`
- "What is the ABA rank of these terms" / "which ASINs get the clicks on this term", and the
  user has no SQP permission, the profile is a Vendor profile, or the terms are not in the
  store's SQP rows -> `get_aba_search_term_rank`
- "Is 30% ACOS high" / "what target should I set" / "how do we compare with the industry" /
  "did peers move too" -> `get_peer_benchmark`
- "What is our share of voice on X" / "who is on page one" / "where do we rank for this keyword" /
  "which Market Insight reports do we have" / "how much quota is left" -> `get_market_insight`
- "Why did spend drop" -> usually **both**: the account tells you what changed, the market
  tells you whether it changed for everyone.

Many real questions need the account first. Find the terms, campaigns or categories worth
asking about with `get_ads_perf` / `get_entity_metadata`, then bring only those here. Pulling
the whole market and filtering afterwards is slow and runs to many pages.

## What the SQP / ABA and benchmark tools share

This section does not apply to `get_market_insight`: it is not single-store, not weekly-only and
has no week alignment. Its rules are in [`references/market-insight.md`](references/market-insight.md).

**Weeks run Sunday to Saturday.** On `get_market_search_perf`, `dateStart` is aligned **back**
to its Sunday and `dateEnd` **forward** to its Saturday, so the window you get is wider than the
one you asked for; `get_peer_benchmark` expands the dates to covering periods the same way, in
weeks or months depending on `timeUnit`. Say the actual window in the answer. Requested span is
at most 90 days on both.

**`get_market_search_perf` covers Seller profiles in US, CA, UK, DE, FR, IT, ES and JP only.**
Anywhere else, or a Vendor profile, has no SQP / ABA data from this tool - that is a coverage
gap, not a finding about the store. A Seller profile without a valid SP-API authorization
(not authorized, or expired) is also not supported by this tool: the first note says so, so
tell the user to authorize SP-API or pick another store instead of suggesting a different term
or date range. `get_aba_search_term_rank` covers the same eight marketplaces, accepts Seller
and Vendor profiles and needs no SP-API authorization, so use it when only ABA rank is needed.
**Coverage also depends on the tenant being onboarded for this data**:
a Seller profile in a covered marketplace with ad spend can still return zero rows. An empty
result on its own does not prove which of the two it is - the weeks, the terms or the ASINs asked
for can also come back empty - so report it as "no data returned; tenant onboarding status to be
confirmed" and name what would settle it, rather than asserting either "not onboarded" or "no
demand" (`references/sqp-aba.md`, "Coverage limits").

**ABA columns come only from weekly rows** (`aggregate: false`), on both grains; aggregated rows
carry none. On `marketAsinQuery` the same term and week repeats on every ASIN row, so its ABA
values repeat too: read them once per term and week and never sum them. The field names and the
`abaStatus` flag are in `references/sqp-aba.md`. For ABA on named
terms without SQP, use `get_aba_search_term_rank`; it returns ABA columns only, and its
`termsWithoutData` (terms ABA does not list) and `missingWeekEnds` (weeks with no ABA data) must be
relayed as "no ABA rank" and "data unavailable", never as a low rank or zero.

**There is no daily grain.** If the user asks about one day, or compares two days, say so and
answer with the week containing that day as background - do not silently present a week as if
it were the day.

**Missing periods are not filled and are not zero**, but "missing" and "filtered out" are two
different things and only one of them is worth telling the user about:

- A week genuinely absent from the data is a gap. For a market-only query the response
  **names the missing weeks for you** - read them out of the response rather than deriving
  them from the rows you got back.
- A week whose rows your own `filters` removed is **not** reported as missing, and should not
  be described as one. The data was there; your threshold excluded it.

Either way a gap is not zero demand and not zero spend, and you should not average across it.

**A result can hold three kinds of row, and they do not mean the same thing.** Say which one a
number came from rather than calling the whole response "market data":

| Row | Source | Has own-store columns |
|---|---|---|
| Main | the store's own SQP table. Market `total_*` repeats on every ASIN row, so the tool de-duplicates it **within the store** per term and week - it is not summed across your ASINs | yes |
| Main, market columns widened | a main-table row kept whole, with only its **market** columns recomputed from the cross-store table over weeks the store itself has no row for | yes - but they cover fewer weeks than the market columns beside them |
| Supplemented | the **cross-store** market table, filling terms the store's table has no row for at all | no - they stay empty, never `0` |
| `marketOnly: true` | the cross-store market table for the whole query | none are returned |

Supplementing happens on an ordinary query too, not only under `marketOnly` - but only when you
gave exact terms, did not pass `asins`, are not querying by ASIN, and every metric filter is a
market metric. With an own-brand or share filter in play it is skipped on purpose: a missing
main-table row might just mean your filter excluded it, and filling it would read as "the store
never ran this term". The response reports how many rows were filled and how many had weeks
extended - relay that instead of presenting the set as uniform.

Widening the market columns of a main row happens only on `aggregate: true`, and only when no
metric filter is set. On such a row `marketWeekCount` is larger than `weekCount`, so the
own-over-market ratio is **not** a share for one period and understates the real share - check
the two before quoting one. Details in [`references/sqp-aba.md`](references/sqp-aba.md).

**Nothing here joins to your ad data.** Pull each side separately and put them together in the
answer. Two traps that follow:

- SQP purchases and ad orders use **different attribution** (24 hours vs 7 / 14 days). Never
  subtract one from the other to derive organic sales.
- Market click-through rate, the store's own ASIN click-through rate and the ad click-through
  rate have **three different denominators**. Never compare them as if they were the same
  number. Details in [`references/sqp-aba.md`](references/sqp-aba.md).

## What the tools already do for you

Do not redo these in post-processing - doing them twice is the failure mode.

| Already done | So |
|---|---|
| ABA click / conversion share is converted to 0-100 | Do not multiply by 100 again |
| ACOS percentiles are derived from reversed ROAS percentiles | Do not invert them yourself; P25 is already the good end |
| Week alignment, de-duplication of market totals, rate recomputation when aggregating | Just read the numbers - but know which de-duplication you got, see below |
| Low-sample flagging | Read the `*LowSample` flags instead of applying your own thresholds |

Both tools return a `meta.hint` carrying the rules that apply to that specific response. Read
it and carry its restrictions into the answer. `get_market_insight` returns the report data
with no `meta.hint`; its rules are in the reference.

## Say what the numbers cannot support

These are the claims that go wrong most often:

1. **"No data" is not "no demand" and not "zero".** Market rows can be missing because the
   term is not in the table, the brand has no peer group, the period has no default category
   node, or the store never ran that term. The response distinguishes these - relay which one.
2. **A low-sample rate is not a finding.** When `*LowSample` is true the rate is still
   returned, but do not rank by it, pick terms with it, or call performance good or bad on it.
3. **Peer benchmarks are per brand, not per category**, and there is no campaign-level
   benchmark. See the Benchmark reference before judging a single campaign - the default
   answer there is "do not use it".
4. **SQP share is share of a search term's shopper activity; share of voice is share of the
   results page.** They come from different tools (`get_market_search_perf` and
   `get_market_insight`). When the user says "share" without saying which, say which one you
   are giving them.
5. **The term list is capped.** SQP keeps at most 100 search terms per ASIN per week, so any
   "all our terms" list is really "the top 100 per ASIN" - say so when listing.

## Before answering

1. State the actual aligned week window and any missing weeks.
2. Say which rows are market-only, which carry own-store data, and which are low-sample.
3. When you used peer data, say the brand, the category level, the ad product and the goal -
   those four decide which peer group the numbers came from.
4. Keep ad data and market data visibly separate in the answer; do not present a combined
   figure that no single source produced.
5. For Market Insight, name the report (ID, name, marketplace), the date window, the metric and
   whether it is weighted.
