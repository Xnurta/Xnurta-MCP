<!-- Split out of SKILL.md (Output Format); SKILL.md keeps the naming rules and a pointer here. -->
# Ads structure analysis - output templates

The naming rules for entities in the report stay in SKILL.md, "Output Format".

## markdown mode

```markdown
# Ads Structure Analysis · {profile_name}
**Dimension**: {campaignType / marketplace / portfolio / dayOfWeek / hourOfDay / campaignTier}
**Period**: {dateStart} ~ {dateEnd}
{If conversion figures for the window are still maturing, or a section is based on a partial sample, note it here}

## 1. Structural share

| Segment | Spend share | Sales share | ACOS | ROAS | CPA |
|---|---|---|---|---|---|
| SP | {pct} | {pct} | {acos}% | {roas} | {cpa} |
| SB | ... | ... | ... | ... | ... |
| SD | ... | ... | ... | ... | ... |

{Show only when includeTrend=true: weekly ACOS/CPA for each segment, not only the ending snapshot.}

### Weekly segment trend (ACOS / CPA)

| Segment | Week 1 | Week 2 | Week 3 | Week 4 | ... |
|---|---|---|---|---|---|
| SP · ACOS | {pct}% | ... | ... | ... | ... |
| SP · CPA | {value} | ... | ... | ... | ... |
| SB · ACOS | ... | ... | ... | ... | ... |
| SB · CPA | ... | ... | ... | ... | ... |

{Call out any material mid-period change instead of letting the ending snapshot average it away.}

## 2. Structural imbalance diagnosis

- **Overinvested / underperforming**: {segment} — {pct} of spend, only {pct} of sales, ACOS {pct} worse than account average
- **Underinvested / outperforming**: {segment} — ...

{Segments below the 2% spend-share floor: mention briefly as "too small to be structurally significant," don't over-analyze}

{Only when breakdownBy=campaignTier:}

### Campaign tiers (five spend bands)

| Tier | Campaigns | Spend share | ACOS | CPC | CVR | Average order value |
|---|---|---|---|---|---|---|
| A (Head) | ... | ... | ... | ... | ... | ... |
| ... | ... | ... | ... | ... | ... | ... |
| E (Long tail) | ... | ... | ... | ... | ... | ... |

**Shape**: {flat / head worst / long tail worst / middle worst / indeterminate because fewer than 5 campaigns, fewer than 3 valid tiers, or a tier has at least 2% spend but no sales}; spread {x}pt -> {action}
{List any tier with spend but no orders separately with tier, spend, and spend share.}
{If the best and worst valid tiers are each dominated by different campaign purposes at 60% or more of tier spend, state that the gap is mainly about campaign purpose, not campaign size; treat tier shape as context and rerun by purpose.}
{Show empty or zero-sales tiers as "—" and exclude them from spread and worst-tier classification.}
**Fragmentation**: campaigns with spend average {n} normalized 30-day clicks; median {n}, P25
{n}. Over 200: {count} campaigns ({pct}, {spendShare} of spend); 100-200: {count}
({pct}, {spendShare}); under 100: {count} ({pct}, {spendShare}).

| Campaigns needing more observation (<100 normalized 30-day clicks) | Clicks | Spend |
|---|---:|---:|
| ... | ... | ... |

{m} enabled campaigns have zero spend ({pct} of enabled campaigns). Investigate launch date,
future start date, inventory/eligibility, bid, or budget before recommending archive.

## 3. {Sub-scenario title, when subScenario is present}

{spDeepDive: manual vs auto targeting table; sbNtb: NTB section; weekdayWeekend: weekday vs weekend table}

## 4. Structural recommendations

1. **{action}** {target}
   - Evidence: {data}
2. ...

---
_Generated: {timestamp} · Data source: Xnurta MCP · Skill: xnurta-ads-structure-analysis v{version}_
```

## structured_report mode

```json
{
  "dimension": "campaignType",
  "period": {"start": "...", "end": "..."},
  "dataFreshnessWarning": null,
  "segments": [{"segment": "...", "spendShare": ..., "salesShare": ..., "acos": ..., "roas": ..., "cpa": ..., "tooSmallToAnalyze": false}],
  "trend": null,
  "imbalances": [{"segment": "...", "type": "overinvested|underinvested", "evidence": "..."}],
  "subScenario": null,
  "campaignSample": {"clicksPerCampaign30d": 0, "medianClicks30d": 0, "p25Clicks30d": 0, "buckets": [{"level": "sufficient|limited|observe", "campaigns": 0, "campaignShare": 0, "spendShare": 0}], "observeCampaigns": [{"campaign": "...", "amazonCampaignId": null, "clicks30d": 0, "spend": 0}], "zeroSpendEnabled": 0, "zeroSpendShare": 0},
  "campaignTier": null,
  "recommendations": [{"priority": 1, "action": "...", "target": "...", "evidence": "..."}]
}
```
`"campaignTier"` is `null` unless `breakdownBy=campaignTier`; then it is
`{"tiers": [{"band": "A", "campaigns": 12, "spend": 2140.5, "sales": 8808.6, "spendShare": 0.21, "acos": 24.3, "cpc": 1.12, "cvr": 9.4, "orderValue": 49.1, "valid": true, "invalidReason": null}], "shape": "flat|headWorst|tailWorst|middleWorst|notJudged", "notJudgedReason": null, "functionGap": null, "spreadPp": null, "tailGapPp": null, "fragmentation": {"clicksPerCampaign30d": 0, "medianClicks30d": 0, "p25Clicks30d": 0, "buckets": [{"level": "sufficient|limited|observe", "campaigns": 0, "campaignShare": 0, "spendShare": 0}], "observeCampaigns": [{"campaign": "...", "amazonCampaignId": null, "clicks30d": 0, "spend": 0}], "zeroSpendEnabled": 0, "zeroSpendShare": 0}}`
- one entry per band A-E, empty bands included with `campaigns: 0` and `valid: false`; `invalidReason` is `empty` (no campaigns) or `zeroSales` (spend but no sales), `null` for a valid band; `functionGap` is `null` unless the best and worst valid bands are each dominated by a different function, then `{"bestBand": "A", "bestFunction": "...", "worstBand": "B", "worstFunction": "...", "source": "campaignType|targetingType|namingConvention"}` (`namingConvention` only after the user confirmed it); `notJudgedReason` is `null` unless `shape` is `notJudged`, then `tooFewCampaigns`, `insufficientValidBands` or `materialZeroSalesBand` (a zero-sales band with 2% or more of spend); undefined
ratios are `null`, never 0. Units: `acos` and `cvr` in percent (×100, like the tool's own fields), `spendShare`, `campaignShare` and `zeroSpendShare` as fractions, `cpc`, `spend` and `orderValue` in the report's currency. In this mode `segments` holds the same five bands.
`campaignSample` is populated on every run from Step 2d. When `campaignTier` is also present,
its `fragmentation` value must be identical to `campaignSample`, not a separately recomputed result.
`"trend"` is `null` when `includeTrend=false`; otherwise it's `[{"segment": "...", "weekly": [{"weekStart": "...", "acos": ..., "cpa": ...}]}]` — one entry per segment, each with its own array of weekly points.
