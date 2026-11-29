# Legacy Migration Reference

## Context

This migration consolidates multiple historical skills into unified `nia-content-production` system.

## Historical Skills

Previous skills scattered across:

1. **nia-xhs-topic-gate**: Topic validation, six-layer gate, 100-point scoring
2. **nia-xhs-html** / **nia-xhs-interactive-html**: HTML visual production
3. **nia-ai-video-editing**: Video editing routing
4. **nia-content-visual-production**: Visual system design
5. **Various RC iterations**: RC1-RC6 with different focuses

## Consolidation Strategy

### Preserved as External Integration

- `nia-xhs-topic-gate`: Mature, stable, well-tested. Integrate via path discovery.
- `nia-xhs-interactive-html`: Existing visual production. Route to it for HTML.
- `content-os-video-edit` / `nia-video-editing-os`: Video editing infrastructure. Route to it.
- `content-inbox.py`: Existing workflow entry. Preserve, don't replace.

### Consolidated into New System

- **Research**: Expanded from 6-gate to 9-gate, explicit evidence classification, source limitations
- **Editorial**: Script-first principle previously implicit, now explicit module
- **Media**: Three series, six routes previously ad-hoc, now structured routing
- **Learning**: Measurement was scattered or absent, now unified module

### Retired/Superseded

- Parallel RC versions: Consolidated into single migration version
- Duplicate HTML skills: Route to canonical `nia-xhs-interactive-html`
- Scattered visual specs: Consolidated into DESIGN.md
- Implicit writing rules: Consolidated into VOICE.md and writing adapter

## Directory Structure Mapping

### Old Structure (Scattered)

```
os/content/skills/xiaohongshu/
├── nia-xhs-topic-gate/
├── nia-xhs-html/  (or nia-xhs-interactive-html)
├── nia-ai-video-editing/
├── nia-content-visual-production/
└── [various RC versions]/
```

### New Structure (Unified)

```
os/content/skills/xiaohongshu/nia-content-production/
├── SKILL.md (unified entry)
├── DESIGN.md (visual system)
├── VOICE.md (writing voice)
├── README.md
├── CHANGELOG.md
├── modules/
│   ├── research.md (9-gate, evidence, limitations)
│   ├── editorial.md (script-first)
│   ├── media.md (3 series, 6 routes)
│   └── learning.md (real outcomes)
├── adapters/
│   ├── design.md (route to HTML skills)
│   ├── writing.md (route to de-AI skills)
│   └── editing.md (route to video tools)
├── references/
│   └── legacy-migration.md (this file)
├── scripts/
│   └── control.py (unified CLI)
└── tests/
    └── [behavioral tests]
```

### Integration Approach

- Discovery checks: `~/NiaOS/os/content/skills/xiaohongshu/[skill-name]`
- Fallback checks: `~/.nia/skills/[skill-name]`
- Repository fallback: If installed version not found, use repo copy (if applicable)
- Never silently fail: Report discovered/not discovered for each dependency

## Migration Path

### Phase 1: Audit (Current)

- [x] Identify all historical skills
- [x] Map capabilities and overlaps
- [x] Determine what to preserve vs. consolidate
- [x] Document migration strategy

### Phase 2: Unified Entry (Current)

- [x] Create nia-content-production skeleton
- [x] Write SKILL.md, DESIGN.md, VOICE.md
- [x] Create module documentation
- [x] Create adapter specifications
- [x] Write control.py CLI
- [x] Write tests

### Phase 3: Integration (Pending)

- [ ] Install to `~/NiaOS/os/content/skills/xiaohongshu/nia-content-production`
- [ ] Verify discovery of existing skills (topic-gate, HTML, video)
- [ ] Test routing through adapters
- [ ] Confirm existing inbox workflow preserved
- [ ] No breakage of existing functionality

### Phase 4: Real Production Test (Pending)

- [ ] HFE topic re-research with 9-gate depth
- [ ] Script-first editorial with narrative audit
- [ ] Multi-engine visual comparison
- [ ] Edit plan generation and validation
- [ ] Full chain: research → editorial → design → media → release check
- [ ] Measure against learning.md metrics

### Phase 5: Stabilization (Pending)

- [ ] Address issues found in Phase 4
- [ ] Independent review
- [ ] Human readthrough of all outputs
- [ ] Benchmark validation against quality rubric
- [ ] Real publication decision (not auto-publish)
- [ ] Version 0.1.0-migration → 0.1.0 (remove migration tag)

## Known Issues from RC6 and Earlier

### From Migration Request Audit

1. **External skills installation incomplete**: Design and writing skills exist as git clones but output verification missing
2. **HFE research quality issues**: Invented formula, guessed model scores, wrong dates
3. **Image acquisition failures**: Multiple attempts to download paper figures failed; some HTML used redrawn data instead of original evidence
4. **PPT-feel HTML**: Despite multiple iterations, still lacks high-quality photography, composition, image-text integration
5. **Research depth insufficient**: Stopped at paper recap and surface analysis
6. **Logical jumps between pages**: Narrative chain adjusted but needs stricter editorial review
7. **Real narration and video editing unverified**: No actual recording/editing test completed
8. **Historical source code incomplete**: Not all original skill source obtained and merged
9. **GitHub sync failed**: Multiple 403 errors, cannot claim successful sync
10. **Test suite location unknown**: RC6 claimed 40 regression tests passed, but no test suite found in provided files

### Addressed in This Migration

- **Consolidated architecture**: Single entry point, clear module boundaries
- **Explicit research standards**: 9-gate with evidence classification and limitation documentation
- **Script-first editorial**: Mandatory narrative audit before visual decomposition
- **Honest validation**: Tests check real validation logic (rejection/acceptance), not fake pass claims
- **Honest reporting**: Dependency inventory reports observed state, no fake invocations
- **Status transparency**: Labeled "migration work in progress", not claiming stability

### Still Pending

- External design skills: Require user installation, then output verification
- External writing skills: Require user installation, then fact preservation validation
- Browser automation: Requires setup for real image acquisition
- Video tools: Require setup and real editing test
- Real human assets: Narration recording, footage - requires human action
- Full production test: HFE topic re-research and complete chain
- GitHub sync: Need proper authentication and permission verification

## Compatibility Notes

### Backward Compatibility

- Existing `content-inbox.py`: Not modified, preserved as-is
- Topic-gate: Integrated via discovery, not modified
- HTML skill: Integrated via discovery, not modified
- Video skills: Integrated via discovery, not modified

### Breaking Changes

- None to existing workflows (migration adds parallel capability, doesn't remove)
- Future: If this migration proves superior, may deprecate scattered RC versions
- But deprecation requires real validation first

### Transition Support

- Users can run old and new systems in parallel during migration
- New system uses existing skills where possible (via adapters)
- Clear documentation of what's new vs. preserved
- Honest labeling of what's tested vs. pending

## Success Criteria for Migration Completion

1. **Installation**: Successfully installs to canonical location, symlink works, discoverable
2. **Integration**: Discovers and routes to existing topic-gate, HTML, video skills correctly
3. **Research**: 9-gate HFE re-research demonstrates actual depth improvement vs. old version
4. **Editorial**: Script-first with narrative audit produces coherent, natural narration
5. **Design**: Multi-engine comparison produces different candidates, actual renders, real selection
6. **Media**: Route assignment logical, edit plan structured and validatable
7. **Learning**: Tracks real time/cost/career value, not vanity metrics
8. **Quality**: Independent review confirms portfolio-worthy quality
9. **Tests**: All behavioral tests pass (rejection and acceptance cases)
10. **Honesty**: No fake results, no unverified claims, transparent about limitations

Only after all 10 criteria met: Consider removing "migration" label and declaring version 0.1.0 stable.

## References

- Original topic-gate: `os/content/skills/xiaohongshu/nia-xhs-topic-gate/SKILL.md`
- Original architecture: `docs/content/ARCHITECTURE.md`
- Original workflow: `docs/content/CLAUDE_WORKFLOW.md`
- Migration request: (provided in context)
- Observed facts: (provided in context)
