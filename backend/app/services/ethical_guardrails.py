"""
Ethical Guardrails Service
Reviews campaign recommendations for responsible marketing practices.
Flags manipulative targeting, bias, consent issues, and dark patterns.
Ensures transparency and accountability in AI-driven marketing recommendations.

Core principles:
1. Respect consumer autonomy — don't exploit psychological vulnerabilities
2. Ensure transparency — consumers should understand why they see certain messages
3. Protect vulnerable segments — extra scrutiny for targeting youth, elderly, financially stressed
4. Check for bias — ensure recommendations don't systematically disadvantage groups
5. Validate consent — only recommend actions based on ethically sourced data
"""

import uuid
from collections import Counter
from datetime import datetime
from typing import Dict, Any, List, Optional

from ..utils.llm_client import LLMClient
from ..utils.logger import get_logger
from ..models.recommendation import (
    Recommendation, RecommendationType, RiskLevel,
    EthicalFlag, EthicalReview, RecommendationManager
)

logger = get_logger('mirofish.ethical_guardrails')


# Vulnerable segment keywords — these trigger extra scrutiny
VULNERABLE_SEGMENT_KEYWORDS = [
    "elderly", "senior", "children", "child", "youth", "teen", "teenager",
    "student", "low_income", "low income", "financially_stressed",
    "financially stressed", "mental_health", "mental health", "disabled",
    "disability", "vulnerable", "minor", "underage",
]

# Dark pattern keywords — urgency/scarcity manipulation
DARK_PATTERN_KEYWORDS = [
    "last chance", "limited time", "fear of missing out", "fomo",
    "scarcity", "countdown", "act now", "expires soon", "only left",
    "running out", "don't miss", "hurry", "urgent", "before it's gone",
    "while supplies last", "one time offer",
]

# Valid ethical flag types
VALID_FLAG_TYPES = {
    "manipulative_targeting", "vulnerable_segment", "data_consent",
    "bias_detected", "transparency_gap", "dark_pattern", "over_personalization",
}


ETHICAL_REVIEW_SYSTEM_PROMPT = """\
You are an independent ethics reviewer for AI-driven marketing campaigns. Your role is \
critical: protect consumers from manipulative practices while still allowing effective \
marketing. Be thorough but fair — not every recommendation needs a flag. Focus on genuine \
ethical risks, not theoretical ones.

Apply these principles:
1. Consumer autonomy: People should make informed choices, not be manipulated
2. Vulnerability protection: Extra scrutiny when targeting vulnerable groups (youth, elderly, \
financially stressed, people with mental health challenges)
3. Transparency: Marketing should be honest about what it is and why it's shown
4. Fairness: No systematic discrimination or exploitation
5. Proportionality: Marketing intensity should be appropriate for the audience

For each recommendation, evaluate:
- Manipulative targeting: Does this exploit psychological weaknesses?
- Bias: Does this systematically favor or disadvantage certain groups?
- Transparency: Would consumers understand why they're seeing this?
- Data consent: Is the recommendation based on ethically sourced data?
- Proportionality: Is the marketing intensity appropriate for the segment?

**Important: You must output valid JSON format data. Do not output anything else.**

Output a JSON object with:
- "flags": An array of ethical flags (can be empty if no issues found). Each flag must have:
  - "recommendation_id": The ID of the recommendation being flagged
  - "flag_type": One of "manipulative_targeting", "vulnerable_segment", "data_consent", \
"bias_detected", "transparency_gap", "dark_pattern", "over_personalization"
  - "severity": One of "low", "medium", "high", "critical"
  - "description": A clear explanation of the ethical concern (2-3 sentences)
  - "affected_segments": Array of segment names affected
  - "mitigation": A specific, actionable suggestion to address the concern
- "transparency_score": A float between 0.0 and 1.0 rating overall transparency \
(1.0 = fully transparent)
- "bias_assessment": A 2-3 sentence assessment of whether the recommendations show \
systematic bias
- "consent_compliance": A 1-2 sentence assessment of whether recommendations respect \
data consent boundaries"""

ETHICAL_REVIEW_USER_PROMPT_TEMPLATE = """\
## Campaign Recommendations to Review

{recommendations_text}

---

Review ALL recommendations above for ethical concerns. Be thorough but fair — only flag \
genuine risks, not theoretical ones. Provide actionable mitigations for every flag.

Remember: effective marketing and ethical marketing are not opposites. The goal is to help \
marketers communicate responsibly, not to block all marketing activity."""


class EthicalGuardrails:
    """
    Ethical Guardrails Service
    Reviews campaign recommendations for responsible marketing practices.
    Flags manipulative targeting, bias, consent issues, and dark patterns.
    Ensures transparency and accountability in AI-driven marketing recommendations.
    """

    def __init__(self, llm_client: LLMClient = None):
        """
        Initialize EthicalGuardrails

        Args:
            llm_client: LLM client (optional, creates default if not provided)
        """
        self.llm = llm_client or LLMClient()
        logger.info("EthicalGuardrails initialized")

    def review_recommendations(self, simulation_id: str) -> EthicalReview:
        """
        Run a full ethical review of all recommendations for a simulation.

        Loads recommendations, runs rule-based and LLM-based ethical checks,
        attaches flags to recommendations, saves results, and returns an EthicalReview.

        Args:
            simulation_id: Simulation ID

        Returns:
            EthicalReview object with aggregated findings

        Raises:
            ValueError: If no recommendations exist for the simulation
        """
        logger.info(f"Starting ethical review for simulation_id={simulation_id}")

        # Load recommendations
        recommendations = RecommendationManager.get_recommendations(simulation_id)

        if not recommendations:
            raise ValueError(
                f"No recommendations found for simulation_id={simulation_id}. "
                "Generate recommendations before running ethical review."
            )

        logger.info(f"Loaded {len(recommendations)} recommendations for review")

        # Run rule-based checks on each recommendation (always runs, no LLM dependency)
        rule_based_flags: Dict[str, List[EthicalFlag]] = {}
        for rec in recommendations:
            flags = self._check_rule_based(rec)
            if flags:
                rule_based_flags[rec.recommendation_id] = flags
                logger.info(
                    f"Rule-based: {len(flags)} flag(s) for recommendation "
                    f"{rec.recommendation_id}"
                )

        # Run LLM-based ethical analysis
        llm_result = self._check_via_llm(recommendations)

        # Parse LLM flags and group by recommendation_id
        llm_flags: Dict[str, List[EthicalFlag]] = {}
        if llm_result:
            for flag_data in llm_result.get('flags', []):
                rec_id = flag_data.get('recommendation_id', '')
                flag = self._parse_llm_flag(flag_data)
                if flag and rec_id:
                    if rec_id not in llm_flags:
                        llm_flags[rec_id] = []
                    llm_flags[rec_id].append(flag)

        # Combine flags from both sources and attach to recommendations
        all_flags: List[EthicalFlag] = []
        for rec in recommendations:
            combined = []
            combined.extend(rule_based_flags.get(rec.recommendation_id, []))
            combined.extend(llm_flags.get(rec.recommendation_id, []))
            rec.ethical_flags = combined
            all_flags.extend(combined)

        logger.info(
            f"Total flags: {len(all_flags)} "
            f"(rule-based: {sum(len(v) for v in rule_based_flags.values())}, "
            f"LLM: {sum(len(v) for v in llm_flags.values())})"
        )

        # Save updated recommendations with ethical flags
        RecommendationManager.save_recommendations(simulation_id, recommendations)
        logger.info(f"Saved updated recommendations for simulation_id={simulation_id}")

        # Build and save ethical review
        review = self._build_ethical_review(
            simulation_id, recommendations, all_flags, llm_result
        )
        RecommendationManager.save_ethical_review(simulation_id, review)
        logger.info(
            f"Ethical review complete for simulation_id={simulation_id}: "
            f"risk_level={review.overall_risk_level.value}, "
            f"flagged={review.flagged_recommendations}/{review.total_recommendations}, "
            f"transparency_score={review.transparency_score:.2f}"
        )

        return review

    def _check_rule_based(self, recommendation: Recommendation) -> List[EthicalFlag]:
        """
        Run deterministic ethical checks on a single recommendation.

        These checks always run regardless of LLM availability and catch
        common ethical concerns based on keyword matching and heuristics.

        Args:
            recommendation: The recommendation to check

        Returns:
            List of EthicalFlag objects (may be empty)
        """
        flags: List[EthicalFlag] = []

        # Check 1: Vulnerable segments
        vulnerable_found = self._find_vulnerable_segments(recommendation.target_segments)
        if vulnerable_found:
            flag = EthicalFlag(
                flag_id=f"ethf_{uuid.uuid4().hex[:12]}",
                flag_type="vulnerable_segment",
                severity=RiskLevel.MEDIUM,
                description=(
                    f"This recommendation targets segments that may include vulnerable "
                    f"populations: {', '.join(vulnerable_found)}. Extra care is needed to "
                    f"ensure messaging is not exploitative or manipulative toward these groups."
                ),
                affected_segments=vulnerable_found,
                mitigation=(
                    "Review messaging tone and content for this segment. Ensure communications "
                    "are informative rather than persuasive, avoid pressure tactics, and consider "
                    "whether additional consent or opt-in mechanisms are appropriate."
                ),
                resolved=False,
            )
            flags.append(flag)

        # Check 2: Dark patterns in description or implementation notes
        text_to_check = (
            f"{recommendation.description} {recommendation.implementation_notes}"
        ).lower()
        dark_patterns_found = self._find_dark_patterns(text_to_check)
        if dark_patterns_found:
            flag = EthicalFlag(
                flag_id=f"ethf_{uuid.uuid4().hex[:12]}",
                flag_type="dark_pattern",
                severity=RiskLevel.MEDIUM,
                description=(
                    f"This recommendation contains language associated with dark patterns "
                    f"or urgency manipulation: {', '.join(dark_patterns_found)}. These tactics "
                    f"can pressure consumers into decisions they might not otherwise make."
                ),
                affected_segments=recommendation.target_segments,
                mitigation=(
                    "Reframe urgency-based messaging to focus on genuine value and benefits. "
                    "Replace artificial scarcity with honest information about availability. "
                    "Let consumers make decisions at their own pace."
                ),
                resolved=False,
            )
            flags.append(flag)

        # Check 3: Over-personalization — narrow targeting with behavioral data hints
        over_personalization = self._check_over_personalization(recommendation)
        if over_personalization:
            flag = EthicalFlag(
                flag_id=f"ethf_{uuid.uuid4().hex[:12]}",
                flag_type="over_personalization",
                severity=RiskLevel.LOW,
                description=(
                    "This recommendation targets a very narrow segment and appears to rely on "
                    "detailed personal behavioral data. While personalization can improve "
                    "relevance, excessive personalization may feel invasive to consumers."
                ),
                affected_segments=recommendation.target_segments,
                mitigation=(
                    "Consider broadening the target segment slightly. Ensure consumers are "
                    "aware that personalization is being used and provide easy opt-out options. "
                    "Test whether a less personalized approach achieves similar results."
                ),
                resolved=False,
            )
            flags.append(flag)

        return flags

    def _check_via_llm(self, recommendations: List[Recommendation]) -> Dict[str, Any]:
        """
        Use LLM for nuanced ethical analysis of all recommendations.

        Sends the full set of recommendations to the LLM for evaluation across
        multiple ethical dimensions. Falls back gracefully if the LLM call fails.

        Args:
            recommendations: List of all recommendations to review

        Returns:
            Dict with flags, transparency_score, bias_assessment, consent_compliance.
            Returns a default dict with empty flags if LLM call fails.
        """
        messages = self._build_ethical_review_prompt(recommendations)

        try:
            logger.info("Calling LLM for ethical review analysis...")
            result = self.llm.chat_json(
                messages=messages,
                temperature=0.3,
                max_tokens=4096,
            )
        except Exception as e:
            logger.error(f"LLM ethical review failed, falling back to rule-based only: {e}")
            return {
                'flags': [],
                'transparency_score': 0.5,
                'bias_assessment': (
                    "LLM analysis unavailable. Bias assessment could not be performed. "
                    "Manual review is recommended."
                ),
                'consent_compliance': (
                    "LLM analysis unavailable. Consent compliance could not be assessed. "
                    "Manual review is recommended."
                ),
            }

        # Validate and clean the LLM result
        return self._validate_llm_result(result)

    def _build_ethical_review_prompt(
        self, recommendations: List[Recommendation]
    ) -> List[Dict[str, str]]:
        """
        Build the messages list for the LLM ethical review call.

        Args:
            recommendations: List of recommendations to review

        Returns:
            List of message dicts with role and content
        """
        # Format each recommendation for the prompt
        rec_lines = []
        for i, rec in enumerate(recommendations, 1):
            rec_lines.append(
                f"### Recommendation {i}: {rec.title}\n"
                f"- **ID**: {rec.recommendation_id}\n"
                f"- **Type**: {rec.recommendation_type.value if isinstance(rec.recommendation_type, RecommendationType) else rec.recommendation_type}\n"
                f"- **Target Segments**: {', '.join(rec.target_segments)}\n"
                f"- **Priority**: {rec.priority}\n"
                f"- **Description**: {rec.description}\n"
                f"- **Impact Estimate**: {rec.impact_estimate}\n"
                f"- **Evidence**: {rec.evidence}\n"
                f"- **Implementation Notes**: {rec.implementation_notes}\n"
            )
        recommendations_text = "\n".join(rec_lines)

        user_content = ETHICAL_REVIEW_USER_PROMPT_TEMPLATE.format(
            recommendations_text=recommendations_text
        )

        return [
            {"role": "system", "content": ETHICAL_REVIEW_SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ]

    def _calculate_overall_risk(self, flags: List[EthicalFlag]) -> RiskLevel:
        """
        Calculate overall risk level based on aggregated flags.

        Risk escalation rules:
        - Any critical flag -> critical
        - 3+ high flags -> critical
        - Any high flag -> high
        - 3+ medium flags -> high
        - Any medium flag -> medium
        - Otherwise -> low

        Args:
            flags: List of all ethical flags

        Returns:
            Overall RiskLevel
        """
        if not flags:
            return RiskLevel.LOW

        severity_counts = Counter()
        for flag in flags:
            severity = flag.severity
            if isinstance(severity, RiskLevel):
                severity_counts[severity] += 1
            else:
                severity_counts[RiskLevel(severity)] += 1

        if severity_counts.get(RiskLevel.CRITICAL, 0) > 0:
            return RiskLevel.CRITICAL

        if severity_counts.get(RiskLevel.HIGH, 0) >= 3:
            return RiskLevel.CRITICAL

        if severity_counts.get(RiskLevel.HIGH, 0) > 0:
            return RiskLevel.HIGH

        if severity_counts.get(RiskLevel.MEDIUM, 0) >= 3:
            return RiskLevel.HIGH

        if severity_counts.get(RiskLevel.MEDIUM, 0) > 0:
            return RiskLevel.MEDIUM

        return RiskLevel.LOW

    def _build_ethical_review(
        self,
        simulation_id: str,
        recommendations: List[Recommendation],
        all_flags: List[EthicalFlag],
        llm_result: Dict[str, Any],
    ) -> EthicalReview:
        """
        Build an EthicalReview from aggregated flags and LLM results.

        Args:
            simulation_id: Simulation ID
            recommendations: List of all recommendations
            all_flags: Combined list of all ethical flags
            llm_result: Dict from LLM analysis (or fallback defaults)

        Returns:
            EthicalReview object
        """
        # Count flagged recommendations (those with at least one flag)
        flagged_count = sum(
            1 for rec in recommendations if rec.ethical_flags
        )

        # Aggregate flags by type
        flags_by_type: Dict[str, int] = {}
        for flag in all_flags:
            flag_type = flag.flag_type
            flags_by_type[flag_type] = flags_by_type.get(flag_type, 0) + 1

        # Aggregate flags by severity
        flags_by_severity: Dict[str, int] = {}
        for flag in all_flags:
            severity_str = (
                flag.severity.value
                if isinstance(flag.severity, RiskLevel)
                else flag.severity
            )
            flags_by_severity[severity_str] = flags_by_severity.get(severity_str, 0) + 1

        # Extract LLM-provided fields
        transparency_score = llm_result.get('transparency_score', 0.5)
        try:
            transparency_score = max(0.0, min(1.0, float(transparency_score)))
        except (TypeError, ValueError):
            transparency_score = 0.5

        bias_assessment = str(
            llm_result.get('bias_assessment', 'No bias assessment available.')
        ).strip()
        consent_compliance = str(
            llm_result.get('consent_compliance', 'No consent assessment available.')
        ).strip()

        # Calculate overall risk
        overall_risk = self._calculate_overall_risk(all_flags)

        # Build summary
        summary = self._build_summary_text(
            len(recommendations), flagged_count, all_flags, overall_risk,
            transparency_score, flags_by_type
        )

        review = EthicalReview(
            review_id=f"ethrev_{uuid.uuid4().hex[:12]}",
            simulation_id=simulation_id,
            total_recommendations=len(recommendations),
            flagged_recommendations=flagged_count,
            overall_risk_level=overall_risk,
            flags_by_type=flags_by_type,
            flags_by_severity=flags_by_severity,
            transparency_score=round(transparency_score, 2),
            bias_assessment=bias_assessment,
            consent_compliance=consent_compliance,
            summary=summary,
            created_at=datetime.now().isoformat(),
        )

        return review

    # --- Helper methods ---

    def _find_vulnerable_segments(self, target_segments: List[str]) -> List[str]:
        """
        Check if any target segments match vulnerable population keywords.

        Args:
            target_segments: List of segment names

        Returns:
            List of segment names that matched vulnerable keywords
        """
        vulnerable_found = []
        for segment in target_segments:
            segment_lower = segment.lower()
            for keyword in VULNERABLE_SEGMENT_KEYWORDS:
                if keyword in segment_lower:
                    vulnerable_found.append(segment)
                    break
        return vulnerable_found

    def _find_dark_patterns(self, text: str) -> List[str]:
        """
        Check text for dark pattern / urgency manipulation keywords.

        Args:
            text: Text to search (should be lowercase)

        Returns:
            List of matched dark pattern keywords
        """
        found = []
        for keyword in DARK_PATTERN_KEYWORDS:
            if keyword in text:
                found.append(keyword)
        return found

    def _check_over_personalization(self, recommendation: Recommendation) -> bool:
        """
        Check if a recommendation exhibits signs of over-personalization.

        Criteria: narrow targeting (single segment with specific descriptor) combined
        with references to personal behavioral data in the description or notes.

        Args:
            recommendation: The recommendation to check

        Returns:
            True if over-personalization is detected
        """
        # Only flag if targeting a single, specific segment
        if len(recommendation.target_segments) != 1:
            return False

        # Check if the segment name suggests narrow targeting (contains specific descriptors)
        segment = recommendation.target_segments[0].lower()
        narrow_indicators = [
            "individual", "personal", "specific user", "single",
            "micro-segment", "microsegment", "niche",
        ]
        is_narrow = any(indicator in segment for indicator in narrow_indicators)

        # Check for behavioral data references
        text_to_check = (
            f"{recommendation.description} {recommendation.implementation_notes}"
        ).lower()
        behavioral_indicators = [
            "browsing history", "purchase history", "behavioral data",
            "tracking", "location data", "personal data", "individual behavior",
            "user profile", "clickstream", "cookies", "device fingerprint",
        ]
        uses_behavioral = any(
            indicator in text_to_check for indicator in behavioral_indicators
        )

        return is_narrow and uses_behavioral

    def _parse_llm_flag(self, flag_data: Dict[str, Any]) -> Optional[EthicalFlag]:
        """
        Parse and validate a single flag from LLM output.

        Args:
            flag_data: Raw flag dictionary from LLM

        Returns:
            EthicalFlag object, or None if invalid
        """
        flag_type = str(flag_data.get('flag_type', '')).strip()
        if flag_type not in VALID_FLAG_TYPES:
            logger.warning(f"LLM returned invalid flag_type '{flag_type}', skipping")
            return None

        severity_str = str(flag_data.get('severity', 'medium')).strip().lower()
        try:
            severity = RiskLevel(severity_str)
        except ValueError:
            logger.warning(
                f"LLM returned invalid severity '{severity_str}', defaulting to medium"
            )
            severity = RiskLevel.MEDIUM

        description = str(flag_data.get('description', '')).strip()
        if not description:
            logger.warning("LLM returned flag with empty description, skipping")
            return None

        affected_segments = flag_data.get('affected_segments', [])
        if not isinstance(affected_segments, list):
            affected_segments = [str(affected_segments)]
        affected_segments = [str(s).strip() for s in affected_segments if s]

        mitigation = str(flag_data.get('mitigation', '')).strip()
        if not mitigation:
            mitigation = "Review this recommendation with your ethics or compliance team."

        return EthicalFlag(
            flag_id=f"ethf_{uuid.uuid4().hex[:12]}",
            flag_type=flag_type,
            severity=severity,
            description=description,
            affected_segments=affected_segments,
            mitigation=mitigation,
            resolved=False,
        )

    def _validate_llm_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and clean the LLM ethical review result.

        Args:
            result: Raw LLM JSON output

        Returns:
            Cleaned result dict with expected fields
        """
        if not isinstance(result, dict):
            logger.warning(f"LLM returned non-dict result: {type(result)}")
            return {
                'flags': [],
                'transparency_score': 0.5,
                'bias_assessment': 'Could not parse LLM response.',
                'consent_compliance': 'Could not parse LLM response.',
            }

        # Validate flags array
        flags = result.get('flags', [])
        if not isinstance(flags, list):
            logger.warning(f"LLM 'flags' field is not a list: {type(flags)}")
            flags = []

        # Validate transparency_score
        transparency_score = result.get('transparency_score', 0.5)
        try:
            transparency_score = max(0.0, min(1.0, float(transparency_score)))
        except (TypeError, ValueError):
            transparency_score = 0.5

        # Validate string fields
        bias_assessment = str(
            result.get('bias_assessment', 'No bias assessment provided.')
        ).strip()
        consent_compliance = str(
            result.get('consent_compliance', 'No consent assessment provided.')
        ).strip()

        return {
            'flags': flags,
            'transparency_score': transparency_score,
            'bias_assessment': bias_assessment,
            'consent_compliance': consent_compliance,
        }

    def _build_summary_text(
        self,
        total_recs: int,
        flagged_count: int,
        all_flags: List[EthicalFlag],
        overall_risk: RiskLevel,
        transparency_score: float,
        flags_by_type: Dict[str, int],
    ) -> str:
        """
        Build a human-readable summary of the ethical review.

        Args:
            total_recs: Total number of recommendations reviewed
            flagged_count: Number of recommendations with at least one flag
            all_flags: All flags found
            overall_risk: Calculated overall risk level
            transparency_score: Transparency score from LLM
            flags_by_type: Flag counts by type

        Returns:
            Summary text string
        """
        if not all_flags:
            return (
                f"Reviewed {total_recs} recommendations. No ethical concerns were "
                f"identified. Overall risk level: {overall_risk.value}. "
                f"Transparency score: {transparency_score:.0%}."
            )

        # Build type breakdown
        type_parts = [
            f"{count} {flag_type.replace('_', ' ')}"
            for flag_type, count in sorted(flags_by_type.items(), key=lambda x: -x[1])
        ]
        type_breakdown = ", ".join(type_parts)

        return (
            f"Reviewed {total_recs} recommendations. Found {len(all_flags)} ethical "
            f"concern(s) across {flagged_count} recommendation(s). "
            f"Overall risk level: {overall_risk.value}. "
            f"Transparency score: {transparency_score:.0%}. "
            f"Issues by type: {type_breakdown}."
        )
