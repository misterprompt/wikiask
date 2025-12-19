# 🛡️ Anti-Hallucination Policy - Deep Search v9

## Overview

This document describes the anti-hallucination measures implemented in WikiAsk's Deep Search system to ensure all synthesized information is traceable, verifiable, and properly sourced.

---

## Core Principles

### 1. **Source Traceability**
Every factual claim in the synthesis MUST be linked to a numbered source `[X]`.

```
✅ Correct: "Le diabète affecte 10% de la population [1]."
❌ Wrong: "Le diabète affecte 10% de la population."
```

### 2. **Snippet Visibility**
All sources display their original snippet. The AI synthesis can ONLY use information present in these snippets.

### 3. **Non-Verifiable Declaration**
If information is requested but not covered by available sources:
```
"Cette information n'est pas vérifiable dans les sources disponibles."
```

---

## Technical Implementation

### Data Contract

Each source MUST contain:
```json
{
  "id": "unique_identifier",
  "title": "Source title (max 200 chars)",
  "url": "https://...",
  "snippet": "Visible text (max 400 chars)",
  "timestamp": "2024-01-15T10:00:00Z",
  "source_type": "peer_reviewed|official|book|preprint|news|web|data|encyclopedia",
  "provider": "Original domain (PubMed, WHO, etc.)",
  "aggregator": "API used to retrieve",
  "raw_confidence": 0.0-1.0
}
```

### Synthesis Constraints

The AI prompt explicitly forbids:
- Making claims without `[X]` citation
- Inventing statistics or facts
- Extrapolating beyond source content
- Presenting opinions as facts

### Confidence Scoring

```
confidence_score = 0.4 * peer_review_ratio 
                 + 0.3 * freshness_score 
                 + 0.3 * concordance_score
```

| Sub-Score | Description | Weight |
|-----------|-------------|--------|
| peer_review_ratio | % of peer-reviewed/official sources | 40% |
| freshness_score | % of sources < 3 years old | 30% |
| concordance_score | Diversity of providers + types | 30% |

### Human Review Flag

`requires_human_review = true` when:
- `confidence_score < 50`
- `peer_review_ratio < 0.30`
- Detected contradictions between sources

---

## Output Format

### Required Sections (in order)

1. **📋 Résumé Synthétique** - 10-12 lines with inline citations
2. **⚠️ Divergences & Limites** - Contradictions, data gaps
3. **💡 Points Clés** - Bulleted key points with sources
4. **📊 Tableau Académique** - Author | Year | Type | Provider | DOI
5. **❓ FAQ** - 2-3 sourced Q&A
6. **📈 Score de Confiance** - Score + sub-scores + justification
7. **📚 Références Complètes** - Full source list with snippets

### Academic Table Format

```markdown
| # | Auteur/Source | Année | Type | Provider | URL/DOI |
|---|---------------|-------|------|----------|---------|
| 1 | Smith et al.  | 2024  | peer_reviewed | PubMed | [DOI](url) |
```

---

## Validation Checklist

Before deployment, verify:

- [ ] Every factual claim has a `[X]` citation
- [ ] All snippets are visible to the user
- [ ] Academic table is present and complete
- [ ] Confidence score shows sub-scores
- [ ] `requires_human_review` flag is functional
- [ ] Contradictions are explicitly mentioned
- [ ] Non-verifiable info is marked as such

---

## Logging & Audit

Each request logs:
```
[DEEP_SEARCH] request_id=abc123 user_lang=fr providers_consulted=15 
sources_count=42 confidence_score=72 requires_human_review=false elapsed_ms=3450
```

---

## Testing Requirements

### Unit Tests
- Scoring with various source types
- Deduplication accuracy
- Parser output format

### Integration Tests
- End-to-end search flow
- Multi-API orchestration
- Timeout handling

### Anti-Hallucination Tests
- Verify citation presence in prompts
- Verify "non vérifiable" fallback
- Detect contradictions

### Multilingual Tests
- French detection
- English detection
- Hebrew/Arabic detection
- Translation pipeline markers

---

## Security

### Input Sanitization
- Max query length: 500 characters
- Strip HTML/script tags
- Rate limiting per IP

### API Key Management
- Keys stored in environment variables
- Rotation: Monthly
- Access: RBAC controlled

### Error Handling
- Retry with exponential backoff
- Circuit breaker after 3 failures
- Graceful degradation

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| v9 | 2024-12-15 | Complete rewrite with multi-API orchestration |
| v8 | 2024-12-14 | Zone-based reporting |
| v7 | 2024-12-10 | Enhanced synthesis |

---

*Document maintained by WikiAsk Engineering Team*
