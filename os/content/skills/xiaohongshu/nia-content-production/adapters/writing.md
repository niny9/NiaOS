# Writing Adapter

## Purpose

Remove AI flavor while preserving facts. Route to appropriate writing skills. Enforce voice consistency.

## Installed Writing Skills (External)

These require separate installation. Adapter provides discovery and routing, not installation.

### Primary De-AI Skills

1. **Humanizer-zh**
   - Repository: https://github.com/op7418/Humanizer-zh
   - Use for: Chinese natural expression
   - Focus: Remove AI phrasing while keeping meaning

2. **shuorenhua**
   - Repository: https://github.com/MrGeDiao/shuorenhua
   - Use for: Technical facts, terminology, viewpoint preservation
   - Focus: Accuracy over fluency when trade-off required

3. **humanizer**
   - Repository: https://github.com/blader/humanizer
   - Use for: English or CN/EN mixed expression when needed

4. **stop-slop**
   - Repository: https://github.com/hardikpandya/stop-slop
   - Use for: Auxiliary cleanup of repetition and boilerplate

### Integration Strategy

**Do not** mechanically chain all four to rewrite same content. This causes semantic loss.

**Instead**:
1. Identify primary language and issue (CN AI phrasing, technical accuracy, EN/CN mix)
2. Route to appropriate skill
3. Validate facts unchanged
4. If multiple issues, sequence carefully with fact-checking between

## Writing Pipeline

### Stage 1: Fact Lock

Before any rewriting:

```json
{
  "original_text": "[Full text]",
  "fact_inventory": [
    {"claim": "Model X achieved 94% on benchmark Y", "evidence_id": "paper_fig3", "conditions": "using setup Z"},
    {"claim": "Costs $0.50 per 1K requests", "evidence_id": "official_pricing", "conditions": "as of 2026-11"}
  ],
  "technical_terms": [
    {"term": "pass@k", "meaning": "success rate when model attempts task k times", "preserve": true}
  ],
  "viewpoints": [
    {"statement": "Reliability matters more than benchmark score for production", "reasoning": "based on our integration experience"}
  ]
}
```

### Stage 2: Rewrite

Route to appropriate skill with locked facts:

```python
def route_writing(text: str, language: str, issues: list, available_skills: list) -> str:
    """
    Route to appropriate writing skill.

    text: Text to improve
    language: "zh" | "en" | "mixed"
    issues: ["ai_phrasing", "technical_accuracy", "repetition", etc]
    available_skills: List of discovered skill names

    Returns recommended skill name.
    """

    if language == "zh":
        if "technical_accuracy" in issues and "shuorenhua" in available_skills:
            return "shuorenhua"
        elif "ai_phrasing" in issues and "Humanizer-zh" in available_skills:
            return "Humanizer-zh"

    elif language == "en" and "humanizer" in available_skills:
        return "humanizer"

    elif language == "mixed":
        # Handle CN/EN mix carefully
        if "humanizer" in available_skills:
            return "humanizer"

    # Auxiliary cleanup
    if "repetition" in issues and "stop-slop" in available_skills:
        return "stop-slop"

    return None  # Manual review required
```

### Stage 3: Fact Validation

After rewriting, verify fact inventory unchanged:

```python
def validate_facts(original_facts: list, rewritten_text: str) -> dict:
    """
    Check if facts preserved after rewriting.

    Returns validation report.
    """

    validation = {
        "passed": True,
        "issues": []
    }

    for fact in original_facts:
        if not check_claim_in_text(fact["claim"], rewritten_text, fact["conditions"]):
            validation["passed"] = False
            validation["issues"].append({
                "fact": fact["claim"],
                "issue": "missing_or_altered",
                "evidence_id": fact["evidence_id"]
            })

    return validation
```

If facts changed, reject rewrite and retry with stricter preservation instruction.

## Voice Validation

### Prohibited Pattern Detection

Scan for:

```python
PROHIBITED_PATTERNS = [
    # Empty phrases
    r"真正的核心",
    r"底层逻辑",
    r"价值闭环",
    r"赋能",

    # Mechanical transitions
    r"那么接下来",
    r"除此之外",
    r"更重要的是",

    # Work report tone
    r"通过.*实现.*提升",
    r"借助.*完成.*优化",

    # Excessive rhetorical questions
    # (flag if >20% of sentences are questions)

    # Broken short sentences
    # (flag if >30% of sentences are <5 characters)
]
```

Provide specific line numbers and suggested alternatives.

### Natural Narration Check

Remove all section headers. Text should remain coherent.

Test:
1. Read aloud or use TTS
2. Mark anywhere that sounds like:
   - Reading bullet points
   - Reciting outline
   - Switching topics without transition
   - Unnatural phrasing

### Content Contract Consistency

Compare all outputs (title, narration, HTML text, subtitles):

```python
def check_consistency(title: str, narration: str, html_text: str, subtitles: list) -> dict:
    """
    Verify content contract consistent across all forms.

    Returns consistency report.
    """

    contract_elements = extract_contract(narration)  # audience, problem, promise, boundaries

    issues = []

    # Title should match promise
    if not reflects_promise(title, contract_elements["promise"]):
        issues.append({"form": "title", "issue": "promise_mismatch"})

    # HTML should match narration evidence
    if not evidence_aligned(html_text, narration):
        issues.append({"form": "html", "issue": "evidence_mismatch"})

    # Subtitles should match narration
    subtitle_text = " ".join(subtitles)
    if not matches_narration(subtitle_text, narration):
        issues.append({"form": "subtitles", "issue": "narration_mismatch"})

    return {
        "consistent": len(issues) == 0,
        "issues": issues
    }
```

## First-Person Usage Rules

```python
def validate_first_person(text: str, experiment_status: str) -> dict:
    """
    Check appropriate first-person usage based on actual experiment status.

    experiment_status: "completed" | "planned" | "hypothetical"
    """

    first_person_claims = extract_first_person_claims(text)  # "I tested", "I found", "I saved", etc

    issues = []

    for claim in first_person_claims:
        if is_result_claim(claim):  # e.g., "I saved 80%", "I discovered"
            if experiment_status != "completed":
                issues.append({
                    "claim": claim,
                    "issue": "first_person_result_without_completed_experiment",
                    "suggestion": "Use question or plan tone, or complete experiment first"
                })

    return {
        "valid": len(issues) == 0,
        "issues": issues
    }
```

## Integration Notes

- Writing adapter does NOT install external skills. User installs separately.
- Discovery checks standard locations, reports found/not found honestly
- If requested skill not available, reports limitation and suggests fallback
- Fact validation is mandatory. Cannot skip "to improve flow".
- Voice validation provides specific fixes, not vague "make it more natural" comments
- First-person rules enforce evidence standard. No pre-writing unverified results.
