---
name: xnurta-search-term-diagnosis
description: >-
  Diagnose where ad spend goes at the search-term level: tag every search term (keyword vs
  ASIN, branded vs non-branded, order tier), then report spend distribution, brand vs
  non-brand, zero-order waste with negative candidates, harvest candidates for exact match,
  and fragmented exact keywords - with fixed, reproducible rules and thresholds derived from
  the store's own order value and target ACOS. Read-only; execution goes to xnurta-edit-ads.
  Use when the user asks where search-term spend went last month, requests negative candidates, or wants to know which automatic-targeting terms deserve dedicated targeting,
  "search term analysis", "negative keyword candidates", "harvest keywords". Not for
  trend recaps (xnurta-weekly-ads-report / xnurta-monthly-ads-report), campaign-type /
  marketplace structure (xnurta-ads-structure-analysis) or ASIN health
  (xnurta-product-diagnosis). For targeted market-level SQP diagnosis use xnurta-sqp-insight.
metadata:
  version: 1.2.0
---

# Search Term Diagnosis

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

## Scope: a read-only orchestration skill

No MCP tool of its own. It reads with three tools and hands execution to one skill:

| What | Tool | Owning skill - read it first |
|---|---|---|
| Search terms, keyword performance, totals | `get_ads_perf` | [xnurta-query-ads-performance](../xnurta-query-ads-performance/SKILL.md) |
| Exact keywords and existing negatives, campaigns, managed groups, brand names | `get_entity_metadata` | [xnurta-query-entity-metadata](../xnurta-query-entity-metadata/SKILL.md) |
| Keyword creation/change history and recent campaign/ad-group changes | `get_operation_log` | [xnurta-query-operation-log](../xnurta-query-operation-log/SKILL.md) |
| Adding negatives / exact keywords, pausing a keyword | `batch_update_ads` | [xnurta-edit-ads](../xnurta-edit-ads/SKILL.md) |

> **Dependency - install the four skills above alongside this one.** Skills install as
> sibling directories under your agent's skills root (see the
> the installation notes in [README](../README.md)); the `../xnurta-.../` links resolve against it.
> Auth, errors, pagination, date limits and currency rules are in the query skills'
> `references/platform-notes.md` - read it once.

| Reference | Read it when |
|---|---|
| [`references/data-retrieval.md`](references/data-retrieval.md) | Pulling data: which calls, in what order, and the gotchas (filter semantics, field names, paging) |
| [`references/classification.md`](references/classification.md) | Tagging and the five views: exact rules, thresholds, tie-breaks, the reference script |

<!-- shared:run-cost -->
## Before a wide run: say what it costs, and ask for the scope

This skill can read a whole store, which on a large account is the difference between an answer
and a run that burns the user's model budget. **How big the run is, is the user's call - never a
default this skill picks.**

**Ask once, with the other opening questions, before the first bulk pull.** Rank candidates by
spend first so the options carry real numbers, then ask in one line:

> {N} campaigns / {M} ASINs are in scope - all of it is roughly {K} tool calls. The top {n}
> carry {p}% of the spend, the top {n2} carry {p2}%. Run all of it, one of those, or a set
> you name?

Show the shape of the spend rather than a threshold of your own: the user picks the line, and
no cut-off is invented here.

**Get the denominator right, or say you could not.** A page is at most 500 rows, so on a large
store the first page is not the store. Take the total for the same scope and period from one
aggregate call and use that as the denominator, then page the ranking in a stable order until
the coverage you are quoting is actually reached. If you cannot get there, quote the coverage
you did reach over the rows you saw - never present 80% of one page as 80% of the store.

**Nobody to answer** - a scheduled or unattended run - is not permission to read everything, and
it is the one place this skill does pick a line, because no one can be asked. Take the entities
that carry the **first 80% of spend**, and say so in the **first lines** of the output: scope not
confirmed, this run covers X% of spend over N of M entities, these parts were not looked at.
An unconfirmed scope must never read as a complete picture. 80% is a convention, not a measured
optimum - it is registered as an unvalidated threshold.

**It is also the lowest-priority rule here.** A scope the user gave wins; so does a scope already
confirmed in a hand-over file - a prep change log, a restore plan - which is reused as it stands and
**never narrowed on this skill's own initiative**. The 80% fallback is for read-only analysis with no
scope of its own. It never trims a restore list, never decides which writes happen, and never
shrinks a set someone already confirmed.

**Totals are not what gets narrowed.** Store and account totals stay store-wide, from one
aggregate call; a report whose totals move with the scope is wrong. The scope decides only which
entities get examined one by one. Either way, the report says what the run covered and what it left out.

**A step this skill says must see every row still sees every row.** Where its own rules reject a
pre-screen - a ranking that filters nothing in practice, a count, a total - that step is outside
the scope question; narrow the rest around it.

Four habits that cost nothing:

- **Pull once per question, reuse it** - **within one analysis pass**, for history that cannot have
  changed since you read it. Never reuse a snapshot where the point is what is true *now*:
  monitoring the live window, the stale check before a write, the read-back after one, a resumed
  step and an undo all re-read, every time, however recently the same window was pulled.
- **Never loop a tool that takes a list.** One call with 200 ids, not 200 calls.
- **Say each thing once.** Advice that is identical for every campaign in a group belongs to the
  group, said once - repeating it per entity is the largest avoidable part of the output.
- **Going past the agreed scope means coming back.** Say what is missing and what it would take;
  never quietly widen it.
<!-- /shared:run-cost -->

## Not this skill? Go here

| The user asks | Go to |
|---|---|
| Raw SQP / ABA market search data | `xnurta-query-market-data` |
| Which products have a problem | `xnurta-product-diagnosis` |
| Why one ASIN or parent ASIN underperforms | `xnurta-asin-deep-dive` |
| Budget used or left today, which campaigns are capped and since when | `xnurta-query-entity-metadata` -> `references/budget-usage.md` (flat budget fields on `entity=campaign`, no dates; dates only for out-of-budget timing) |

## Output language

The skill documentation and examples are written in English. Answer in the user's language and
pass the matching `language` value to `get_ads_perf` so returned display text is consistent.

## Principles

1. **Classification is computation, not judgement.** Labels and thresholds are fixed rules
   (see `classification.md`). Run them as code when you can; never re-label a term by feel.
   The same data must produce the same lists and totals every time.
2. **Thresholds come from the customer's own numbers** - average order value and one
   store-wide target ACOS - never a fixed dollar amount.
3. **Describe, then prescribe.** Spend distribution and brand share are descriptions. Only
   the zero-order list, harvest list and fragments carry actions.
4. **Brand terms are an input.** Pre-fill them, never decide them: a brand name can be a
   common word.
5. **Don't fight the AI, don't hide from it.** Terms in managed groups that already run
   automatic negation or harvesting are still listed - labelled, not skipped.
6. **Read-only.** Every change goes through `xnurta-edit-ads` with its own preview and
   confirmation.
7. **Current state beats historical spend.** Before proposing a negative, check the current
   negative keyword/target coverage at every source campaign or ad group. Historical spend
   does not prove a term is still leaking after a negative was added.
8. **Protect proven terms and young experiments.** A currently weak exact keyword that
   converted in the immediately preceding equal-length period is a diagnostic case, not a
   direct pause. A young or low-click exact keyword is insufficient evidence, not a
   consolidation candidate.
9. **A 30-day zero is a question, not a verdict.** Before proposing a negative, verify the term
   over 60 / 90 days, and check whether you already run it as a keyword where it spent - if you
   do, the instrument is a pause or a lower bid, not a negative. Both steps in
   `references/classification.md`.

## Workflow

### Step 1 - Scope and three inputs

Resolve the store with `get_user_authorized_context`. **One store per run** - thresholds
are in the store's currency and order value.

- **Period**: default the 30 days ending **3 days before today** (e.g. asked on 10/12 ->
  9/10-10/9). The last few days' orders may not be attributed yet, which would make
  zero-order judgements too harsh. Say so in the answer. Other periods are fine; order
  thresholds are scaled to 30 days (`classification.md`).
- **Scope**: whole store by default; named campaigns, or a product (ASIN / parent ASIN) -
  for a product the result is the search terms of the ad groups that contain it, not traffic
  attributed to the ASIN (`data-retrieval.md` -> Narrowing the scope).

Pull data-retrieval calls 1, 3 and 9 first - the pre-fills below come from them. Then confirm
three inputs, the first two **pre-filled by you**:

1. **Brand terms.** Pre-fill the brand from `get_entity_metadata(entity='asin')` ->
   `asinBrand`, then list candidates found in the period's search terms: sub-brands and
   product-line names that appear in the store's own `asinTitle`s, other spellings of the
   brand (spacing, other scripts), and close misspellings. Let the customer tick them and
   add more, including competitor brand terms if they want. Never treat an unconfirmed
   candidate as a brand term.
2. **Target ACOS** - one number for the whole store: ask what ACOS the store should target. If the
   customer has none, use the **unfiltered whole-store ACOS** for the period and say in the first line of the
   answer that the thresholds use it and can be recomputed. **Do not use managed-group
   target ACOS as the threshold** - stores have dozens of groups with targets that vary
   widely and are often set high on purpose; managed groups are only used to label switches.
   A product/campaign-scoped run therefore needs a separate unfiltered store-total call for
   this fallback; never derive the fallback from the scoped total.

3. **Product stage** - mature, or new / in launch. It sets the harvest threshold (4 vs 2
   orders in 30 days). Ask; do not infer it from listing dates.

Optional: a **negative whitelist** of word roots that must never be proposed as negatives
(e.g. brand / model / year roots for compatibility products). Ask once; reuse the inputs in
later runs in the same conversation.

### Step 2 - Pull the data

Full call plan and gotchas: [`references/data-retrieval.md`](references/data-retrieval.md).
In short: scoped totals plus an unfiltered store total for the fallback target; search terms
with orders; zero-order terms above the threshold; source match types; exact keywords in use
and their current/prior performance; current negative coverage; candidate keyword age/change
history; brand data; managed-group switches for the listed terms only. **Do not page through every search term** - the zero-order small
terms are derived from totals.

### Step 3 - Classify and save

Apply [`references/classification.md`](references/classification.md) and **save the result to
a file first** (one row per search term with its labels and numbers, plus the totals). The
answer and any export are built from that file, never from a fresh query or a recomputation,
so the conversation and the file always agree.

### Step 4 - Answer

Lead with the scope line, then five short parts:

1. **Spend distribution (V1)**: a small table - core (≥3 orders), potential (1-2), zero-order above the
   one-order target spend, zero-order small terms - with spend, share and ACOS; keyword and
   ASIN traffic shown separately where it matters. Zero-order small terms are one line with
   their amount; never list them term by term. Then add **where small unconverted spend comes
   from**, measured at search term x match type (`data-retrieval.md`) and named as such -
   for example, "48% of low-spend, zero-order traffic by search term and match type came from broad automatic targeting" - plus the top
   campaigns when search-term x campaign detail was pulled. Point to where to look (harvest the
   good terms there, check its negatives, split it out to watch it); don't recommend pausing a
   match type on this number alone.
2. **Branded / non-branded (V2)**: brand share of the listed keyword spend, brand
   ACOS, non-brand ACOS and the ratio,
   and the direction (`classification.md` -> V2). Skip V2 with a reason if the customer
   declined to give brand terms.
3. **Zero-order waste (V3)**, in three groups (`classification.md` -> V3):
   - **zero-order exact keywords** - your own exact keywords with no orders and spend above
     the threshold. Pause only when the immediately preceding equal-length period also had
     zero orders. If it previously converted, label it **historically proven, investigate**
     and show the prior performance, relevant changes, and any other enabled exact keyword
     carrying the same normalized text;
   - **negative candidates** - count, spend, top 10, each with its action (negative exact for
     keywords, negative product targeting for ASINs) and a label when the managed group
     already has automatic negative targeting on. Only rows the 60 / 90-day check confirmed are
     listed as actions; terms that converted over the longer window go to keep / lower bid, and terms
     whose source ad group did not resolve are listed as source unresolved. Subtract current
     negative coverage first:
     fully covered terms are **already handled**, partially covered terms list only the
     uncovered source campaigns/ad groups, and only uncovered destinations remain actionable;
   - **zero-order terms you already run as keywords** - an enabled keyword with the same text,
     at any match type, in an ad group the spend came from: not proposed as a negative; name the
     keyword and review its own performance and history before suggesting any bid or status change.
     A broad or phrase keyword can convert on other queries, so this term's zero orders alone do
     not justify pausing or lowering the whole keyword. A paused keyword with the same text does
     not count - the term stays a negative candidate (noting the paused keyword) unless current
     negatives cover every source or a source ad group has no enabled entrance left.

   Brand terms, the store's own ASINs and whitelisted roots are held back and counted at the
   end.
4. **Harvest candidates (V4)**: count, orders, top 10 with source match type. Mention managed groups whose
   harvesting is off.
5. **Targeting fragmentation (V5)**: enabled exact keywords with ≤3 orders in 30 days - count,
   zero-order count and spend. Split them into **eligible for review** versus **insufficient
   sample**. A fold-back suggestion for a mature product requires at least 14 complete observed
   days and 10 clicks; unknown age is insufficient evidence. Never use campaign age as keyword age.

End by offering the complete list and asking which candidates the user wants to act on.

### Step 5 - Export and hand-off

- **Export** (only if asked): four sheets from the saved file - all tagged search terms,
  negative candidates, harvest candidates, fragmented keywords. Counts and spend must match the
  answer exactly.
- **Execution**: this skill writes nothing. For requests to negate terms, add exact keywords, or pause a keyword,
  hand the rows - with campaign type, campaign and ad group from data-retrieval call 10 - to
  `xnurta-edit-ads` and follow its resolution, preview and confirmation rules. Its route
  limits decide what is possible:
  - SP keyword negatives: `negativeKeyword + create` (campaign level, SP only);
  - SB keyword negatives: `negativeKeyword + copy` to the ad group (SB accepts ad-group level
    only);
  - ASIN negatives: `negativeTarget + create` at ad-group level, and only into a
    product-targeting ad group - edit-ads refuses others;
  - harvest: `keyword + create` (SP / SB); pause: `keyword + updateStatus`.

  Suggest re-running in about 30 days.

## Example

> **Customer**: Review last month's search terms and show where the spend went.
>
> **AI**: Before calculating, please confirm three inputs. The product brand is Acme; the search
> terms also contain "acme pro" and "akme". Should both count as brand terms? What store-wide
> target ACOS should I use? If none is set, I can use the store's actual 30-day ACOS of 32%.
> Finally, is the product mature or in launch?
>
> **Customer**: Count both, use a 35% target, and treat it as mature.
>
> **AI**: Sep 10-Oct 9 search-term spend was $18,420. The most recent three days are excluded
> because orders may not be fully attributed.
> - **Spend distribution**: Core terms with at least three orders accounted for 41% of spend at
>   22% ACOS. Zero-order terms above the $14 one-order target-spend threshold accounted for 13%.
>   Another 24% went to many small zero-order terms; 52% of that traffic came from broad automatic
>   targeting.
> - **Branded / non-branded**: Brand terms accounted for 12% of keyword spend at 9% ACOS.
>   Non-brand ACOS was 3.4 times brand ACOS, so the account relies mainly on non-brand traffic.
> - **Zero-order waste**: Seven active exact keywords had no orders and spent $260 in total. For
>   example, "water jug" spent $41 and is a pause candidate. There were 63 negative candidates
>   with $2,410 spend; "replacement filter cartridge" spent $96 with no orders and is a negative
>   exact candidate. Twenty-one candidates belong to managed groups with Add negative targets on.
>   Four zero-order terms are also active exact keywords and were withheld from the negative list.
> - **Harvest candidates**: 18 terms. For example, "water filter pitcher" generated six orders
>   in 30 days at 24% ACOS from automatic targeting and has no dedicated exact keyword.
> - **Targeting fragmentation**: Of 310 enabled exact keywords, 190 generated at most three orders
>   in 30 days and spent only $640 in total.
>
> Would you like the complete list, and which candidates should be handed off for execution?

## Data boundaries

- **Search-term report only covers what it covers.** SP and SB search terms are both in it
  (verified 2026-10 on a store with SB: 99.8% of SB spend). SD has no search terms.
- **Attribution lag.** The default period stops 3 days before today; if the user insists on
  including recent days, warn that zero-order counts will be overstated.
- **Totals vs listed rows.** Zero-order small terms are derived as total minus listed parts,
  so they have an amount and a source split but no term list.
- **No bids.** This skill never suggests bid values or bid changes, including "lower the bid";
  a zero-order exact keyword gets "pause", not "bid down".
- **Not covered**: keyword-ranking feasibility, cannibalisation between variants, listing /
  stock / price attribution.

## Error handling

| Situation | Handling |
|---|---|
| A metric filter returns `unknown field` | The metric must also be in `metrics` (see `data-retrieval.md`) |
| A grouped query with a metric filter returns nothing | Metric filters apply after grouping - see `data-retrieval.md` |
| `hasNextPage` stays true | Keep paging; never classify on a partial page set |
| Very little spend in the period (a few hundred in store currency) | Say the sample is thin and the lists are indicative |
| Customer declines brand terms | Skip V2 and say why; keep the other views |
