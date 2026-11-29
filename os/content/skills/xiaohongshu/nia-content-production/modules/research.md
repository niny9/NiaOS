# Deep Research Module

## Nine Gates

Expands original six-layer topic gate to nine-gate deep research for complex technical topics.

### Original Six (from topic-gate)

1. **Account Match**: Reinforces "Nia = AI Product Builder" positioning
2. **User Need Strength**: Specific who, what scenario, what problem
3. **Distribution Potential**: Audience, pain point, result, contrast, value
4. **Asset Value**: Case, portfolio, product method, eval, template, skill, workflow
5. **Differentiation**: Unique task, constraint, experiment, failure, product trade-off
6. **Verifiability**: Demo, run record, screenshot, baseline, time, cost, failure evidence

### Three Additional Research Gates

7. **Mechanism Depth**: Not surface feature description
   - Distinguish official claim vs. verified mechanism
   - Identify key parameters, constraints, design choices
   - Explain why this approach vs. alternatives
   - Show failure modes and boundaries

8. **Comparative Context**: Not isolated claim
   - Horizontal: other models/tools/methods at same capability level
   - Historical: how this changes from previous versions/approaches
   - Alternative explanations for same phenomenon
   - Identify what baseline/denominator matters

9. **Independent Verification**: Not trust-the-claim
   - What can we actually test with available resources?
   - What requires model API, computation, data we lack?
   - What's reproducible vs. one-time demo?
   - Document verification attempt, success/failure, cost

## Evidence Types

Explicitly classify each piece of evidence:

### Primary Evidence

- **Official**: Company blog, paper, documentation (proves claim made, not claim truth)
- **Experiment**: Our own test with recorded input/output/version/cost
- **Third-party test**: Independent reproduction with disclosed method
- **Raw data**: Actual numbers, not summary/interpretation

### Secondary Evidence

- **Diagram/Illustration**: Official mechanism explanation (proves explanation given)
- **Demo**: Showcased capability (proves demo existed, not general reliability)
- **Comparison**: Side-by-side with disclosed baseline
- **Case study**: Real-world application with context

### Supplementary

- **Expert commentary**: Disclosed affiliation and basis
- **Community report**: Aggregate user experience with sample size
- **Historical trend**: Previous versions for context
- **Analogous system**: Similar tech for mechanism intuition

### Non-Evidence

- Marketing copy without data
- Undisclosed test conditions
- Cherry-picked examples without failure rate
- Hypothetical scenarios
- Vibes/feelings without measurement

Document evidence type, source, date/version, what it supports, what it doesn't support.

## Ten Source Review Limitations

Honestly document research constraints. Not weakness, but boundary clarity.

1. **No model API access**: Cannot independently test claimed capability
   - Alternative: Review public tests, check consistency, note discrepancies
   - Mark claims as "Official claim, not independently verified"

2. **No computation budget**: Cannot reproduce expensive experiments
   - Alternative: Review methodology, check math, assess plausibility
   - Estimate cost, document why we can't verify

3. **No proprietary data**: Cannot verify results on closed datasets
   - Alternative: Check if methodology applies to public data
   - Note difference between claimed and verifiable domains

4. **No specialized equipment**: Cannot test hardware-dependent features
   - Alternative: Review specs, compare to known benchmarks
   - Clearly separate spec review from performance verification

5. **Time constraint**: Cannot wait for long-running experiments
   - Alternative: Design quick proxy test, note limitation
   - Or defer claim, don't fabricate fast test

6. **Platform access**: Cannot test region/tier-locked features
   - Alternative: Review public documentation, note access requirement
   - Don't extrapolate from different tier/region

7. **Sample size**: Cannot test statistical significance
   - Alternative: Small-N observation for mechanism intuition only
   - Explicitly state "observed in X samples, not statistical claim"

8. **Domain expertise**: Cannot evaluate specialized field claims
   - Alternative: Consult expert, cite their assessment with attribution
   - Or limit scope to general product/engineering aspects

9. **Language/cultural barrier**: Cannot assess localized content quality
   - Alternative: Assess structure/method, note content evaluation limitation
   - Don't review translation quality in language we can't judge

10. **Temporal validity**: Tool/model changed since publication
    - Alternative: Note version tested, document current version difference
    - Don't assume old test applies to new version

## Research Output Structure

```markdown
# [Topic] Deep Research

## Research Question

[Specific question user needs answered to make decision]

## Nine-Gate Assessment

1. Account Match: [status + reasoning]
2. User Need: [status + reasoning]
3. Distribution: [status + reasoning]
4. Asset Value: [status + reasoning]
5. Differentiation: [status + reasoning]
6. Verifiability: [status + reasoning]
7. Mechanism Depth: [status + reasoning]
8. Comparative Context: [status + reasoning]
9. Independent Verification: [status + reasoning]

## Evidence Table

| Claim | Evidence Type | Source | Date/Version | Supports | Limitations |
|-------|---------------|--------|--------------|----------|-------------|
| ...   | ...           | ...    | ...          | ...      | ...         |

## Mechanism Analysis

[How it works, key parameters, design choices, failure modes]

## Comparative Context

[Horizontal comparison, historical context, alternative explanations]

## Verification Attempts

[What we tested, method, results, cost, what we couldn't test and why]

## Research Limitations

[Which of ten limitations apply, specific gaps, how we addressed]

## Conclusion

[Answer to research question with confidence level and remaining uncertainty]

## Recommended Next Steps

[What user should do with this information]
```

## Integration

Research output feeds editorial module. Editorial decides:
- What evidence makes it to final content
- How to present uncertainty honestly
- Whether to defer publication pending verification
- How to structure narrative from research

Research completeness ≠ content completeness. May have 30 pages research, 6 pages final content.
