# Market Insight - `get_market_insight`

A Market Insight report watches a set of keywords on one Amazon marketplace and records who is
on the search results page each time the page is crawled: share of voice (SOV) and rank, by
brand, ASIN and keyword. `get_market_insight` reads those reports, their settings and the
tenant's quota. It is **read-only**: it cannot create, edit, pause, share or download a report.

It does not work like the other tools in this skill:

- **It reads reports, not a store.** There is no top-level `profileId`. Reports belong to the
  tenant of the current login, and every metric query names one report by its ID (`taskId`).
- **A report only knows its own keywords, marketplace, pages and schedule.** A keyword that is
  not in the report has no data there - that is a gap in the report, not zero presence.
- **Its numbers describe the page, not shoppers.** SOV and rank are not SQP share, ABA rank or
  ad results; see "Pick the tool from the question" in [`../SKILL.md`](../SKILL.md).

## Call shape

Three arguments: `operation` (required), `dimension` (only where the table says so) and
`parameters` (an object).

```json
{
  "operation": "list",
  "dimension": "brand",
  "parameters": {"taskId": 84, "startDate": "2026-11-01", "endDate": "2026-11-07"}
}
```

| `operation` | `dimension` | Returns | Needs in `parameters` |
|---|---|---|---|
| `total_reports` | omit | the reports this user can see, paged | nothing; filters optional |
| `report_detail` | omit | a report's configuration, schedule and configured keywords | `id`, or `reports` |
| `quota` | omit | the tenant's quota balance, or a usage preview | nothing, or schedule fields |
| `list` | `brand` / `asin` / `keyword` | a paged metric table | `taskId`, `startDate`, `endDate` |
| `trend` | `brand` / `asin` / `keyword` | a metric time series | `taskId`, `startDate`, `endDate` |
| `detail_total` | `brand` / `asin` / `keyword` | period totals and comparison for **one** brand, ASIN or keyword | the three above + `deep` |
| `detail_trend` | `brand` / `asin` / `keyword` | a detailed time series for **one** brand, ASIN or keyword | the three above + `deep` |
| `flower` | `brand` / `asin` | SOV distribution (the rose chart) | `taskId`, `startDate`, `endDate` |
| `bubble` | `asin` / `keyword` | SOV bubble chart data | the three above; `keyword` also needs `profileIds` |
| `keyword_traffic_keywords` | omit | up to 100 keywords ranked by the selected SOV metric | `taskId`, `startDate`, `endDate` |

- A `dimension` on an operation that takes none fails with `Omit dimension for operation <op>`.
  A missing or unsupported one fails with `For operation <op>, dimension must be one of ...`.
- **Each operation accepts a fixed set of parameter names.** Anything else fails with
  `Unsupported Market Insight parameter: <name>` - do not carry a parameter from one operation
  to another (a `taskId` on `total_reports`, a `reportName` on `list`). `null` values are dropped.
- **IDs are JSON integers here**: `taskId`, `id`, `reports[].id` and each entry of `profileIds`.
  A string fails with `<field> must be a positive integer`. The one exception is the `profileId`
  inside `asinSearch` items, which is a decimal string.

## Step 1 - find the report

Every metric query needs a `taskId`. If the conversation has not already settled which report,
find it first; never guess an ID.

### `total_reports` - search or list

All fields are optional.

| Field | Type | Notes |
|---|---|---|
| `reportName` | string | case-insensitive substring |
| `marketPlace` | string[] | site codes, e.g. `["US"]`. A bare string fails with `marketPlace must be an array of marketplace codes` |
| `reportVersions` | int[] | `[2]` current (default), `[1]` legacy, `[1,2]` both |
| `frequency` | string[] | `weekly`, `daily`, `dailyOnce`, `hourly` |
| `pageCount` | int[] | `1`, `2` or `3` - how many results pages the report crawls |
| `visibilityType` | int[] | `0` public, `1` private |
| `reportType` | int[] | `0` regular, `1` predefined |
| `userId`, `excludeTaskId`, `creationStatus` | int[] | creator IDs, report IDs to leave out, creation status |
| `status` | int[] | accepted, but does not filter the result |
| `page`, `pagelimit` | int | default `1` and `10` |
| `orderBy`, `orderKey` | string | default `desc` by `createdAt`. Other keys: `reportName`, `marketPlace`, `countryCode`, `pageCount`, `frequency`, `expiredAt`, `creationStatus`, `visibilityType`, `status`, `createdBy`, `userId`, `weekStart`, `updatedAt`, `keywordCount` |

The result carries `total` (how many reports match) and `list` (this page; each row has `id`,
`marketPlace`, `reportName`). **The default page holds 10 reports.** Read pages until you have
`total` rows before saying "these are all the reports" or "this is the only match".

**Without `reportVersions`, only current-version reports come back.** For "which reports do we
have", or when the report asked for may be an older one, pass `"reportVersions": [1, 2]`. If you
searched the default only, say the list covers current-version reports.

### `report_detail` - read settings

Use **exactly one** of the two forms, and nothing else in `parameters`:

```json
{"id": 84}
```

```json
{"reports": [{"id": 84}, {"marketPlace": "US", "reportName": "Dog food - weekly"}]}
```

- The `reports` form returns `total` and `list`, in request order. Each item is either `{"id"}`
  or `{"marketPlace", "reportName"}` - no other keys, no mixing inside one item.
- **A name lookup needs the full report name, case-sensitive, and its site code.** It is not the
  substring match of `total_reports`. `No visible report matches <site> / <name>` means no report
  has exactly that name on that site; `Multiple visible reports match ... Use a report ID to
  disambiguate` means several do.
- **The name lookup searches current-version reports only** - it does not pass
  `reportVersions`. So `No visible report matches` does not prove the report is missing: search
  `total_reports` with the name and `"reportVersions": [1, 2]`, and when exactly one report
  matches, read it by `id`.
- When several reports fit what the user said and nothing tells them apart, show the candidates
  (ID, name, marketplace) and ask. Do not pick the newest or the first one.
- `The report is unavailable to this user` (`permission_denied`): the report does not exist or
  this user cannot see it. A different ID is the fix, not a retry.

## Step 2 - query metrics

For `list`, `trend`, `detail_total`, `detail_trend`, `flower`, `bubble` and
`keyword_traffic_keywords`.

### Always required

| Field | Rule |
|---|---|
| `taskId` | positive integer |
| `startDate`, `endDate` | `YYYY-MM-DD`, in the report marketplace's time zone, `endDate` on or after `startDate` |
| `deep` | `detail_total` / `detail_trend` only: the full brand name, ASIN or keyword that matches `dimension` |

For an explicit comparison period pass `prevStartDate` **and** `prevEndDate` together, same
format and order; one without the other fails with `<field> is required`.

### Choosing the metric

`placement` selects the metric. Name the value you used in the answer.

| Group | `placement` values |
|---|---|
| Overall | `totalSov`, `natureSov` (organic), `adSov` |
| Sponsored Products | `spAdSov`, `spaAdSov`, `spvAdSov` |
| Sponsored Brands | `sbAdSov`, `sbvAdSov`, `sbpAdSov`, `sbbAdSov` |
| Top of search | `tosAdSov`, `topSBSov`, `topSBPSov`, `topSBVSov`, `topSBBSov` |
| Top 5 / top 10 positions | `top5Sov`, `top10Sov`, `top5NatureSov`, `top10NatureSov`, `top5SpAdSov`, `top10SpAdSov` |
| Rank, on operations that take one | `totalRank`, `organicRank`, `paidRank` |

The tool lists these values without defining the sub-formats further. When the user asks for a
format you cannot map to one value with certainty, say which value you used instead of
presenting it as the exact match. `keyword_traffic_keywords` defaults to `totalSov`.
A value the report service does not accept fails with `Invalid Market Insight placement`.

Other switches:

| Field | Type | Meaning |
|---|---|---|
| `isWeighted` | boolean | weighted SOV instead of unweighted. Say which one the number is |
| `frequency` | string | aggregation: `hourly`, `daily`, `dailyOnce` (daily), `weekly`, `monthly` |
| `dow` | int | week start: `0` Sunday, `1` Monday. Anything else fails with `dow must be 0 (Sunday) or 1 (Monday)` |
| `isCompare` | boolean | include the period comparison |
| `isTotal` | boolean | aggregate scope for a trend |
| `top10Only` | boolean | `flower`: keep the chart to the top ten where that applies |
| `lang` | string | default `en` |

### Narrowing the rows

| Field | Type | Notes |
|---|---|---|
| `keywords`, `brand`, `brandName`, `category` | string[] | |
| `pageNo` | int[] | **Amazon results pages to count**, e.g. `[1]` or `[1,2]`. It does not page the response |
| `search`, `exactSearch`, `exceptSearch` | string | substring, exact and exclusion match |
| `multiSearch`, `multiExactSearch`, `multiExceptSearch` | string[] | the array forms of the three above |
| `asins` | string[] | ASIN `list` |
| `asinSearch` | object | see below |
| `profileIds` | int[] | authorized shop IDs from `get_user_authorized_context` |
| `filters` | object[] | thresholds: `field` (e.g. `totalSov`, `searchResult`), `operator` and bounds. `more or equal` with `min`, `less` with `max`, `between` with `min` and/or `max` (inclusive) |
| `metricFilters` | object[] | legacy form (`metric`, `filterType` `0` value / `1` rank, `minValue`, `maxValue`). Use `filters` |

`asinSearch` has `searchType` (`asin`, `parentAsin` or `sku`) and one list, and no other keys:

```json
{"searchType": "asin", "asins": [{"asin": "B0XXXXXXXX"}]}
```

```json
{"searchType": "sku", "sku": [{"sku": "SKU-1", "profileId": "4404871489220462"}]}
```

`asin` / `parentAsin` use `asins`, with `profileId` optional on each item; `sku` uses `sku`, and
each item **must** carry `profileId`. Every `profileId` - here and in `profileIds` - must be one
of the user's authorized shops, or the call fails with `profile_out_of_range`.

### Rules that differ by operation

| Operation | Rule | Error text |
|---|---|---|
| `list`, `dimension: keyword` | use `brand`; `brandName` is rejected | `For keyword list, use brand instead of brandName` |
| `detail_total` / `detail_trend`, `dimension: asin` | `brand` and `brandName` are rejected. To check an ASIN belongs to a brand, run `list` with `dimension: asin`, `brand` and `asins` first | `ASIN drilldowns do not support brand or brandName...` |
| `trend`, `dimension: asin` | top-level `asins` is rejected; filter with `asinSearch` | `For ASIN trend, use asinSearch.asins instead of top-level asins` |
| `bubble`, `dimension: keyword` | `profileIds` must be a non-empty list | `Supply a non-empty list of authorized profileIds` |
| `detail_trend`, `dimension: asin` | the report's visibility is checked before the query | `The report is unavailable to this user` |

### Sorting and paging

- `list` pages with `page` and `pagelimit`. `detail_trend` also takes `pageSize`, which wins over
  `pagelimit` when positive. **One page is not the table**: before a total, a ranking or a
  "top N", read the pages the question needs - and only those.
- `keyword_traffic_keywords` returns at most 100 keywords. For a report with more, 100 is the
  cap, not the report's keyword count; the count is in `report_detail`.
- `orderBy`: `asc`, `desc`, `ascending` or `descending`.
- `orderKey` is a metric, a rank or a dimension field. Accepted names: the `placement` values
  above, the matching counts (`searchResult`, `natureSearchResult`, `adSearchResult`,
  `spSearchResult`, `sbSearchResult`, `tosSearchResult`, `top5SearchResult`,
  `top10SearchResult` and the other `*SearchResult` forms), `totalRank`, `organicRank`,
  `paidRank` and their `*RankPage` forms, and `brand`, `brandName`, `asin`, `keyword`, `week`,
  `date`. Anything else fails with `orderKey must be a supported report field`.
- `list` rejects `date` and `week` as `orderKey` (`orderKey cannot be date or week for list`).
  Only `detail_trend` also accepts a specific date (`YYYY-MM-DD`) as `orderKey`.

## `quota`

| Call | Returns |
|---|---|
| no `parameters` | the tenant's balance |
| `taskId` only | that report's used quota in `estimatedQuota`; `usedQuota` and `remainingQuota` still describe the tenant |
| `marketPlace` (a **string** here, not an array) or `taskId`, plus schedule fields | a usage forecast for that configuration |

Schedule fields: `pageCount` (integer 0-3, default 0), `keywordCount` (integer, default 0),
`frequency` (`weekly` default, `daily`, `dailyOnce`, `hourly`), `runDate` and `excludeDate`
(strings, `YYYYMMDD-YYYYMMDD`, either end may be empty), `scheduleTimes` (a JSON array **encoded
as a string**, e.g. `"[\"Mon_09:00\"]"`, up to 168 slots). The legacy hourly form uses
`scheduleCount` (integer 0-168) with `scheduleCounts` (a string of 7 comma-separated counts,
Monday to Sunday, 0-24 each).

**A forecast is not usage.** Keep three things apart in the answer: what a report is configured
to do (`report_detail`), what a configuration would cost (`quota` preview), and what was
actually observed (the metric operations).

## Errors

| Error type | Text | What to do |
|---|---|---|
| `invalid_params` | any message quoted above; `custom-report rejected this request (HTTP 400).`; `Invalid Market Insight placement`; `Invalid Market Insight metrics` | fix the named parameter; retrying unchanged fails again |
| `permission_denied` | `The report is unavailable to this user` | the report is not visible to this user: use another report or ask its owner. Not a retry |
| `permission_denied` | `custom-report denied this request`; `Market Insight requires a user and tenant identity` | an access problem on the account; name it and stop |
| `profile_out_of_range` | a `profileId` or `profileIds` entry is outside the user's authorized shops | pass only shop IDs from `get_user_authorized_context` |
| `service_unavailable` | `The report is not ready yet. Please try again later.` | say the report is not ready and try later; it is not "no presence on the page" |
| `service_unavailable` | `Market Insight could not retrieve data from custom-report.` | retry the same call later |
| `business_error` | `custom-report could not complete the Market Insight request (code <n>).` | relay the code; do not guess the cause |

A missing `market_insight:read` scope is an authorization gap, not one of these - see the
permission table in [`../SKILL.md`](../SKILL.md).

## Before answering

1. **Name the report**: ID, name and marketplace, then the date window, the metric
   (`placement`), weighted or unweighted, and the results pages if `pageNo` was set.
2. **Read field names from the response.** The tool passes the report data through as it is:
   no `meta.hint`, no notes, no renamed columns. Do not assume a field is there because another
   tool has it, and do not present a field you did not receive as empty or zero.
3. **The selectable metrics are SOV, rank and result counts.** Spend, clicks, orders and sales
   are not among them: the store's own come from `get_ads_perf`, and a competitor's are not
   available from any tool here. Report another field (a title, a price) only if the response
   actually carries it.
4. **Do not add or average SOV yourself** across keywords, pages or periods. Ask the tool for
   that scope (`keywords`, `pageNo`, the dates, `isTotal`). How it combines crawls is not stated,
   so do not describe the method either.
5. **Stay inside what was asked.** Page and compare only the reports, keywords and periods the
   user named; a second report on the same keyword is a separate row, never merged into the first.
