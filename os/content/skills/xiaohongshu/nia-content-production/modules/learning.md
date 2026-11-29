# Learning Module

## Real Outcomes, Not Skill Counts

Measure actual results, not vanity metrics.

### What to Measure

1. **Net Human Time**
   - Total time including: research, production, review, revision, re-shoots
   - Subtract: time saved by tools/automation
   - Honest accounting of human attention hours
   - Track per piece and per series

2. **Cost**
   - Model API costs (by model/provider)
   - Tool subscriptions allocated to this piece
   - Asset costs (stock images, fonts, music licenses if applicable)
   - Opportunity cost (what else could have been done)

3. **Career Evidence**
   - Portfolio case quality (1-5 scale with criteria)
   - Eval methodology reusability
   - Product decision framework value
   - Demonstrated capability (not claimed skill list)

### What Not to Measure

- Number of skills installed
- Lines of code written
- Features added to system
- Internal process complexity

System sophistication ≠ content quality.

## Measurement Structure

### Per-Piece Tracking

```json
{
  "piece_id": "hfe-frontier-eval-2026-11",
  "series": "拆AI",
  "route": "RouteC_HTML_Enhanced",
  "publish_date": "2026-11-29",

  "time_tracking": {
    "research_hours": 4.5,
    "writing_hours": 2.0,
    "production_hours": 3.0,
    "review_revision_hours": 1.5,
    "total_human_hours": 11.0,
    "tool_time_saved_estimate": 2.0,
    "net_human_hours": 9.0
  },

  "cost_tracking": {
    "api_costs": {
      "claude_fable_research": 2.50,
      "claude_fable_writing": 1.00,
      "total": 3.50
    },
    "asset_costs": 0,
    "allocated_subscription": 5.00,
    "total_cost": 8.50
  },

  "career_value": {
    "portfolio_quality": 4,
    "portfolio_quality_note": "Strong eval methodology, clear trade-offs, honest limitations",
    "eval_method_reusable": true,
    "product_decision_framework": true,
    "demonstrated_capability": ["model_evaluation", "benchmark_analysis", "cost_quality_tradeoff"]
  },

  "platform_metrics": {
    "views": null,
    "engagement_rate": null,
    "new_followers": null,
    "note": "Fill after 48h"
  }
}
```

### Series-Level Analysis

Quarterly review:

```json
{
  "quarter": "2026-Q4",
  "pieces_published": 8,
  "series_distribution": {
    "速报": 2,
    "拆AI": 4,
    "Build": 2
  },

  "time_analysis": {
    "total_human_hours": 72,
    "avg_per_piece": 9.0,
    "trend": "decreasing",
    "efficiency_note": "Research module reducing repeat work"
  },

  "cost_analysis": {
    "total_cost": 68.00,
    "avg_per_piece": 8.50,
    "roi_note": "Cannot measure direct revenue, track portfolio value"
  },

  "career_impact": {
    "strong_cases": 3,
    "portfolio_additions": ["frontier_eval", "agent_harness", "build_chatcut_integration"],
    "skill_demonstrations": ["model_evaluation", "product_tradeoff_analysis", "real_build_documentation"],
    "external_recognition": null
  },

  "platform_growth": {
    "follower_growth": null,
    "engagement_trend": null,
    "top_performing_topics": null
  },

  "learnings": [
    "Comparative content (Route D) resonates more than isolated reviews",
    "Honest limitation disclosure increases trust, doesn't hurt engagement",
    "Need more Build series with finished products, not just processes"
  ]
}
```

## Career Value Rubric

### Portfolio Quality (1-5 scale)

**5 - Exceptional Case**:
- Novel problem or approach
- Complete methodology disclosed
- Independent verification with honest results
- Clear applicability to real work
- Demonstrates rare capability

**4 - Strong Case**:
- Clear problem definition
- Solid methodology
- Real experiment with documented limitations
- Reusable framework
- Demonstrates valuable capability

**3 - Acceptable Case**:
- Defined scope
- Reasonable method
- Some verification
- Provides useful reference

**2 - Weak Case**:
- Vague problem
- Unclear method
- Minimal verification
- Limited reusability

**1 - Not Portfolio-Worthy**:
- News recap
- Feature list
- No independent work
- Cannot demonstrate capability

### Demonstrated Capability Assessment

Not self-claimed skill tags. What this piece actually proves:

- **Model Evaluation**: Designed test, ran comparison, documented methodology
- **Benchmark Analysis**: Interpreted metrics, identified limitations, provided context
- **Product Trade-off Analysis**: Identified constraints, compared approaches, made recommendation
- **System Integration**: Built working integration, documented process, measured results
- **Cost Analysis**: Measured actual costs, calculated trade-offs, provided decision framework
- **Failure Analysis**: Documented what didn't work, why, and what that reveals

Each capability requires evidence in the piece. Cannot claim "demonstrated model evaluation" if only discussed others' benchmarks.

## Growth Measurement

### Platform Metrics (Descriptive, Not Target)

Track but don't optimize for:
- Views
- Engagement rate
- New followers per piece
- Comment quality (not just quantity)
- Share/save ratio

### Warning Signs

- Spending >12 hours per piece regularly (unsustainable)
- Cost per piece >15 yuan without clear portfolio value
- Multiple pieces rated <3 portfolio quality (not serving career)
- Zero external recognition after 20+ pieces (not reaching target audience)
- Chasing metrics without portfolio/revenue progress

### Success Indicators

- Portfolio pieces cited in real job discussions
- Specific methodology adopted by others
- Inbound collaboration requests matching target work
- Demonstrated capability leading to opportunity
- Content serving NEXIS business development

## Learning Capture

### After Each Piece

- What worked better than expected?
- What took longer than expected?
- What would I do differently?
- What did I learn that applies to next piece?
- What capability did this actually demonstrate?

### Quarterly Review

- Which pieces drove most career value?
- Which topics resonated with target audience?
- Where are we spending time that doesn't return value?
- What capabilities are we claiming vs. demonstrating?
- How is this advancing Career / NEXIS / IP goals?

### Annual Assessment

- Did this content system advance career goals?
- What portfolio cases matter most looking back?
- What could we stop doing without loss?
- What external validation did we receive?
- Is this sustainable for another year?

## Integration with Production

Learning module receives:
- Time logs from each stage (research, editorial, production, review)
- Cost records (API, tools, assets)
- Quality assessments (editorial review, portfolio value rating)
- Platform metrics (after publication)

Provides:
- Efficiency trends
- Cost trends
- Quality trends
- Topic/format insights
- Sustainability warnings

Does not:
- Auto-optimize for engagement (may sacrifice quality/positioning)
- Chase trending topics without career value
- Add features without clear outcome improvement
- Measure activity instead of results
