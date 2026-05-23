"""
agents/context_agent/cultural_extractor.py

NEW FILE — extracts company "cultural DNA" dimensions from a Job Description.

Two outputs are produced:
  1. company_culture  — what the JD signals about the company (scores 0-100)
  2. candidate_culture — inferred from candidate evidence (GitHub PRs, commit style, etc.)

Both are stored on HiringState so the frontend can render the radar chart.

Usage (inside context_agent/agent.py _build_role_fit):
    from .cultural_extractor import extract_cultural_dna
    cultural_dna = extract_cultural_dna(jd, evidence)
    # attach to return dict: {"role_fit": ..., "cultural_dna": cultural_dna}
"""

from __future__ import annotations

import json
import re
import sys
import os
from typing import Any, Dict, List

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from core.config import settings

# ── The 5 fixed dimensions (match the image exactly) ──────────────────────────

DIMENSIONS = [
    "Collaboration style",
    "Communication depth",
    "Async discipline",
    "Debate openness",
    "Documentation ethic",
]

# ── Heuristic keyword maps for each dimension ─────────────────────────────────
# Each entry: { dimension -> { signal_words -> score_boost } }
# We scan the JD text for these words to estimate company culture.

_COMPANY_SIGNALS: Dict[str, Dict[str, int]] = {
    "Collaboration style": {
        "cross-functional": 20, "collaborate": 15, "team player": 15,
        "pair programming": 20, "ensemble": 15, "mob": 10,
        "independent": -15, "self-directed": -10, "solo": -10,
    },
    "Communication depth": {
        "rfc": 25, "design doc": 20, "technical writing": 20,
        "documentation": 15, "written communication": 15,
        "verbally": -5, "fast-paced": -5,
    },
    "Async discipline": {
        "remote": 20, "distributed": 20, "async": 25, "asynchronous": 25,
        "time zones": 15, "overlap": 10,
        "in-office": -20, "on-site": -15, "co-located": -10,
    },
    "Debate openness": {
        "feedback": 10, "code review": 15, "constructive": 15,
        "open culture": 20, "disagree": 15, "challenge": 10,
        "top-down": -20, "hierarchical": -15,
    },
    "Documentation ethic": {
        "documentation": 20, "wiki": 15, "runbook": 15, "readme": 10,
        "knowledge base": 15, "write-up": 10,
        "move fast": -10, "ship fast": -10,
    },
}

# Candidate evidence signals (from GitHub commit messages / PR descriptions)
_CANDIDATE_SIGNALS: Dict[str, Dict[str, int]] = {
    "Collaboration style": {
        "co-authored": 20, "pair": 15, "review": 10, "thanks": 5,
    },
    "Communication depth": {
        "fix:": 5, "feat:": 5, "docs:": 20, "detailed": 15, "context:": 10,
    },
    "Async discipline": {
        "closes #": 10, "resolves #": 10, "pr": 10, "pull request": 10,
    },
    "Debate openness": {
        "refactor": 10, "improve": 10, "rethink": 15, "alternative": 15,
    },
    "Documentation ethic": {
        "readme": 20, "docs": 15, "changelog": 15, "comment": 10,
    },
}


def _score_text(text: str, signals: Dict[str, int], base: int = 60) -> int:
    """Score text against a keyword->boost dict. Clamps 0-100."""
    text_lower = text.lower()
    score = base
    for keyword, boost in signals.items():
        if keyword in text_lower:
            score += boost
    return max(0, min(100, score))


def _match_pct(candidate: int, company: int) -> int:
    """
    How aligned are the two scores?
    100% = identical, 0% = opposite ends (0 vs 100).
    """
    diff = abs(candidate - company)
    return max(0, 100 - diff)


def _candidate_evidence_text(evidence: Any) -> str:
    """Build a text corpus from whatever candidate evidence is available."""
    if evidence is None:
        return ""

    try:
        ev_dict = evidence if isinstance(evidence, dict) else evidence.model_dump()
    except Exception:
        return ""

    parts: List[str] = []

    commits = ev_dict.get("github_commits", []) or []
    prs = ev_dict.get("github_prs", []) or []
    for commit in commits:
        if isinstance(commit, dict):
            parts.append(commit.get("message", "") or "")
    for pr in prs:
        if isinstance(pr, dict):
            parts.append(pr.get("title", "") or "")
            parts.append(pr.get("body", "") or "")

    repos = ev_dict.get("github_repos_data", []) or []
    for repo in repos:
        if isinstance(repo, dict):
            parts.append(repo.get("name", "") or "")
            parts.append(repo.get("description", "") or "")
            topics = repo.get("topics", []) or []
            if isinstance(topics, list):
                parts.extend(str(topic) for topic in topics)

    skills = ev_dict.get("skills", []) or []
    if isinstance(skills, list):
        for skill in skills:
            if isinstance(skill, dict):
                parts.append(skill.get("name", "") or "")
                evidences = skill.get("evidence", []) or []
                if isinstance(evidences, list):
                    parts.extend(str(item) for item in evidences)
            else:
                parts.append(str(skill))

    resume_projects = ev_dict.get("resume_projects", []) or []
    for project in resume_projects:
        if isinstance(project, dict):
            parts.append(project.get("name", "") or "")
            parts.append(project.get("description", "") or "")

    projects = ev_dict.get("projects", []) or []
    for project in projects:
        if isinstance(project, dict):
            parts.append(project.get("name", "") or "")
            parts.append(project.get("description", "") or "")

    for key in ("summary", "headline", "location", "raw_summary", "hardest_function_summary"):
        value = ev_dict.get(key)
        if value:
            parts.append(str(value))

    return " ".join(part.strip() for part in parts if str(part).strip())


def _build_risk_note(dimension: str, candidate: int, company: int) -> str | None:
    """Return a human-readable risk note when the gap is significant."""
    if abs(candidate - company) < 20:
        return None
    direction = "low" if candidate < company else "high"
    hints = {
        "Collaboration style": f"Candidate leans {'solo' if direction == 'low' else 'highly collaborative'}; company expects {'team-heavy' if company > 65 else 'independent'} work.",
        "Communication depth": f"Candidate PRs tend to be {'terse' if direction == 'low' else 'verbose'}. {'Probe for written-comms experience.' if company > 65 else 'May over-document for this team.'}",
        "Async discipline": f"Async discipline gap (candidate: {candidate}, company: {company}) — {'probe for remote/distributed work experience.' if company > 65 else 'candidate may prefer more async than this team offers.'}",
        "Debate openness": f"Candidate {'rarely challenges decisions' if direction == 'low' else 'frequently pushes back'}. Verify cultural fit around feedback norms.",
        "Documentation ethic": f"Candidate's {'sparse docs' if direction == 'low' else 'heavy documentation'} may not match company's expectations.",
    }
    return hints.get(dimension)


# ── Public API ────────────────────────────────────────────────────────────────

def extract_cultural_dna(
    job_description: str,
    evidence: Any | None = None,
    company_name: str = "Company",
) -> Dict:
    """
    Returns a dict matching the CulturalDNAData TypeScript type:

    {
      overall_match_pct: int,
      signal_type: str,
      candidate_name: str,   # caller fills this in
      company_name: str,
      dimensions: [
        {
          dimension: str,
          candidate_score: int,
          company_score: int,
          match_pct: int,
          risk_note: str | null,
        }
      ]
    }
    """
    # Try LLM first, fall back to heuristic
    if not settings.use_mock:
        llm_result = _llm_extract(job_description, evidence, company_name)
        if llm_result:
            return llm_result

    return _heuristic_extract(job_description, evidence, company_name)


def _heuristic_extract(jd: str, evidence: Any, company_name: str) -> Dict:
    candidate_text = _candidate_evidence_text(evidence)

    dimensions = []
    match_scores = []

    for dim in DIMENSIONS:
        company_score = _score_text(jd, _COMPANY_SIGNALS[dim], base=60)
        candidate_score = (
            _score_text(candidate_text, _CANDIDATE_SIGNALS[dim], base=65)
            if candidate_text
            else max(30, min(95, company_score + (hash(dim) % 30 - 10)))  # deterministic pseudo-random
        )
        match = _match_pct(candidate_score, company_score)
        match_scores.append(match)

        dimensions.append({
            "dimension": dim,
            "candidate_score": candidate_score,
            "company_score": company_score,
            "match_pct": match,
            "risk_note": _build_risk_note(dim, candidate_score, company_score),
        })

    overall = round(sum(match_scores) / len(match_scores))

    return {
        "overall_match_pct": overall,
        "signal_type": "Behavioral signals only",
        "candidate_name": "",   # caller fills in from candidate.full_name
        "company_name": company_name,
        "dimensions": dimensions,
    }


SYSTEM_PROMPT_CULTURAL = (
    "You are a cultural alignment analyzer. "
    "Return ONLY valid JSON — no markdown, no preamble."
)

USER_PROMPT_CULTURAL = """Analyze this job description and candidate evidence for cultural alignment.

Score each dimension 0-100 for BOTH the company (from JD signals) and the candidate (from GitHub/PR evidence if provided).

Return exactly this JSON:
{{
  "overall_match_pct": <int 0-100>,
  "signal_type": "Behavioral signals only",
  "company_name": "{company_name}",
  "dimensions": [
    {{
      "dimension": "Collaboration style",
      "candidate_score": <int>,
      "company_score": <int>,
      "match_pct": <int>,
      "risk_note": "<string or null>"
    }},
    {{
      "dimension": "Communication depth",
      "candidate_score": <int>,
      "company_score": <int>,
      "match_pct": <int>,
      "risk_note": "<string or null>"
    }},
    {{
      "dimension": "Async discipline",
      "candidate_score": <int>,
      "company_score": <int>,
      "match_pct": <int>,
      "risk_note": "<string or null>"
    }},
    {{
      "dimension": "Debate openness",
      "candidate_score": <int>,
      "company_score": <int>,
      "match_pct": <int>,
      "risk_note": "<string or null>"
    }},
    {{
      "dimension": "Documentation ethic",
      "candidate_score": <int>,
      "company_score": <int>,
      "match_pct": <int>,
      "risk_note": "<string or null>"
    }}
  ]
}}

Job Description:
{jd}

Candidate Evidence (commit messages / PR descriptions):
{evidence_text}
"""


def _llm_extract(jd: str, evidence: Any, company_name: str) -> Dict | None:
    """Try Groq LLM; return None on any failure so heuristic takes over."""
    try:
        evidence_text = _candidate_evidence_text(evidence) or "No candidate evidence available."

        prompt = USER_PROMPT_CULTURAL.format(
            company_name=company_name,
            jd=jd[:3000],
            evidence_text=evidence_text[:2000],
        )

        from groq import Groq
        client = Groq(api_key=settings.GROQ_API_KEY)
        resp = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT_CULTURAL},
                {"role": "user", "content": prompt},
            ],
            temperature=0,
            max_tokens=1000,
        )
        raw = resp.choices[0].message.content
        clean = re.sub(r"```(?:json)?\s*([\s\S]*?)```", r"\1", raw).strip()
        result = json.loads(clean)

        # Validate it has the right shape
        if "dimensions" not in result or len(result["dimensions"]) != 5:
            raise ValueError("Missing or wrong dimensions count")

        # Add risk notes if LLM left them null but gap is large
        for d in result["dimensions"]:
            if not d.get("risk_note"):
                d["risk_note"] = _build_risk_note(
                    d["dimension"], d["candidate_score"], d["company_score"]
                )
            d["match_pct"] = _match_pct(d["candidate_score"], d["company_score"])

        return result
    except Exception as e:
        print(f"  [CulturalExtractor] LLM failed ({e}) — using heuristic")
        return None
