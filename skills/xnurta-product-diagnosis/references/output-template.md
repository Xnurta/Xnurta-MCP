# Output templates

The two output modes for a product diagnosis. Naming conventions stay in `SKILL.md`.

## markdown mode

```markdown
# Product Diagnosis · {profile_name}
**Granularity**: {asin / parentAsin / variant}  **Scope**: {topN / all / specified ASINs / underperformers only}
**Period**: {dateStart} ~ {dateEnd}
{If conversion figures for the window are still maturing, or a section is based on a partial sample, note it here}
{When profileIds covers multiple stores, use the store list or "{N} stores" in the title and attribute rows in the Store column below.}

## 1. Product ranking

{Use "ASIN" for asin/variant granularity and "Parent ASIN" for parentAsin granularity.}
{Add the Store column only when profileIds covers multiple stores.}

| ASIN / Parent ASIN | Store (multi-store only) | Spend | Ad sales | ACOS | Total sales | TACOS | Orders / conversions | Portfolio tier | Lifecycle stage | Recent status |
|---|---|---|---|---|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... | ... | ... | Star / Core / Long-tail / No ad spend | New / Growth / Mature / Declining / Insufficient data {+ stockout flag} | Stable / Sales down N% / Ad conversions down N% |

## 2. Portfolio tier and lifecycle stage

{State the cutoffs actually used on both axes here, and that the customer can supply their own.}
{Lifecycle window: the 12 complete weeks {lifecycle_start} ~ {lifecycle_end}, separate from the reporting period above.}

**Portfolio tier** (share of this account's spend in the reporting period)
- Star: {N}, contributing {pct} of spend / {pct} of sales
- Core: {N}
- Long-tail: {N}

**Lifecycle stage** (SP advertising age and 12-week total-sales trend {note: `asinOpenDate` is the SP go-live date, not the listing date})
- New: {N}, SP advertising started within the last 90 days
  {and {N} newly advertised but not new - older products whose sales predate their SP go-live date; classified on the trend instead}
- Growth: {N}
- Mature: {N}{, of which N are in a confirmed seasonal downswing}
- Declining: {N}, needs attention{; N unconfirmed against seasonality}
- Insufficient data: {N}

**Cross-tab** (only the cells that are findings need a line)
- Star x Declining: {N} - {list them; this is the priority list}
- Long-tail x Growth: {N}

## 3. Variant comparison (when granularity=variant)

| Variant ASIN | Spend share | ACOS | Buy Box % |
|---|---|---|---|
| ... | ... | ... | ... |

## 4. Product diagnostic cards (Declining / recently deteriorated / underperforming products)

### {ASIN}
- Classification: {portfolio tier}; lifecycle {stage}; recent status {stable / business sales down N% / ad conversions down N%}{; possibly post-promotion}
- Inventory / eligibility: {...}
- Buy Box / return signal: {...}
- Correlated operation history (not ASIN-specific; campaign/ad-group level): {...; label as correlation, not proven causation}

## 5. Recommendations

1. **{Keep / Optimize / Cut}** {ASIN}
   - Evidence: {data}
2. ...

---
_Generated: {timestamp} · Data source: Xnurta MCP · Skill: xnurta-product-diagnosis v{version}_
```

## structured_report mode

```json
{
  "dimension": "asin",
  "period": {"start": "...", "end": "..."},
  "dataFreshnessWarning": null,
  "ranking": [{"entityId": "...", "entityType": "asin|parentAsin", "profileId": null, "profileName": null, "spend": ..., "sales": ..., "acos": null, "totalSalesAmount": ..., "tacos": null, "orderCount": ..., "conversions": ..., "portfolioTier": "star|core|longTail|noAdSpend", "lifecycleStage": "new|growth|mature|declining|insufficientData", "lifecycleEvidence": {"normalizedSlope": null, "peakDrawdown": null, "decliningPath": "drift|cliff|null", "validWeeks": null, "spOpenDateEarliest": null, "spOpenDateIsReproducible": true, "newlyAdvertisedNotNew": false, "stockout": false, "dayAvailability30": null, "yoyChecked": false, "seasonalDownswing": false}, "recentStatus": {"businessSalesDecline": false, "businessSalesChangeRate": null, "adConversionDecline": false, "adConversionChangeRate": null, "comparable": true, "possiblyPostPromotion": false}, "flagged": false, "flaggedBy": []}],
  "portfolioTierSummary": {"star": {"count": ..., "spendShare": ...}, "core": {...}, "longTail": {...}, "noAdSpend": {"count": ..., "spendShare": 0, "totalSalesAmount": ...}},
  "lifecycleStageSummary": {"new": {"count": ...}, "growth": {...}, "mature": {...}, "declining": {...}, "insufficientData": {...}},
  "lifecycleWindow": {"start": "...", "end": "...", "weeks": 12},
  "classificationRules": {"portfolioTier": {"starSpendPrefix": 0.5, "coreSpendPrefix": 0.8, "starAcosRule": "<= target ACOS", "targetAcosSource": "customer|none"}, "lifecycleStage": {"newSpAgeDays": 90, "minValidWeeks": 6, "decliningSlopeMax": -0.10, "decliningDrawdownMin": 0.25, "cliffDrawdownMin": 0.50, "growthSlopeMin": 0.10, "stockoutDaysMax": 7}, "recentDeterioration": {"recentSalesDeclineMin": 0.20, "recentSalesBaselineOrders": 5, "recentSalesBaselineAmount": 42.5, "recentSalesBaselineAmountSource": "derivedFromT|customer", "recentAdOrderDeclineMin": 0.30, "recentAdOrderBaselineMin": 3}},
  "variantComparison": null,
  "diagnosticCards": [{"entityId": "...", "entityType": "asin|parentAsin", "inventoryStatus": "...", "eligibilityIssue": null, "buyBoxSignal": null, "correlatedChanges": [...]}],
  "recommendations": [{"verdict": "keep|optimize|cut", "entityId": "...", "entityType": "asin|parentAsin", "action": "...", "evidence": "..."}]
}
```
`entityId`/`entityType` replace a bare `"asin"` key precisely so each entry is self-describing — a consumer reading one `ranking`/`diagnosticCards`/`recommendations` entry in isolation (not alongside the top-level `dimension`) can still tell whether `entityId` is a child or parent ASIN without cross-referencing back to the top of the payload. `profileId`/`profileName` are `null` when `profileIds` is a single store (nothing to disambiguate); populate them per "Multi-Store and Currency" whenever `profileIds` spans more than one — don't pull the per-store `select` fields upstream and then drop them here.
