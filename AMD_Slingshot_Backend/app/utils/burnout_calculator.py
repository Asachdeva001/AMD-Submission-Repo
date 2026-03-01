"""
app/utils/burnout_calculator.py — Creator burnout score calculator.

Burnout Score Formula:
  - Base: posting_frequency_score × (1 / max(avg_engagement_rate, 0.01))
  - Normalised to 0–100 range
  - Factors: posts per 7 days vs platform-specific healthy baselines

High frequency + low engagement → HIGH burnout risk.
Low frequency or high engagement → LOW burnout risk.
"""

from __future__ import annotations

from app.models.analytics import BurnoutScore

# ── Platform healthy posting frequency baselines (posts/week) ─────────────────
_HEALTHY_FREQ: dict[str, float] = {
    "instagram": 5.0,   # 5 posts/week = healthy
    "twitter":   14.0,  # ~2x/day = healthy
    "linkedin":  3.0,
    "facebook":  4.0,
    "tiktok":    7.0,
    "general":   5.0,
}

# ── Engagement rate thresholds per platform ───────────────────────────────────
_HEALTHY_ENG: dict[str, float] = {
    "instagram": 3.0,    # 3% avg = healthy
    "twitter":   0.5,    # 0.5% = healthy
    "linkedin":  2.0,
    "facebook":  1.0,
    "tiktok":    5.0,
    "general":   2.0,
}


def calculate_burnout_score(
    posts_last_7_days: int,
    avg_engagement_rate: float,
    platform: str = "general",
) -> BurnoutScore:
    """
    Calculate creator burnout score and produce a recommendation.

    Args:
        posts_last_7_days: Number of posts published in the last 7 days.
        avg_engagement_rate: Average engagement rate (%) over that period.
        platform: Target platform for baseline comparison.

    Returns:
        BurnoutScore pydantic model.
    """
    plat_key = platform.lower()
    healthy_freq = _HEALTHY_FREQ.get(plat_key, _HEALTHY_FREQ["general"])
    healthy_eng = _HEALTHY_ENG.get(plat_key, _HEALTHY_ENG["general"])

    # 0.0 → 1.0: how over-posted the creator is vs healthy baseline
    freq_ratio = min(posts_last_7_days / max(healthy_freq, 1), 3.0)  # cap at 3× overpost

    # 0.0 → 1.0: how under-performing they are vs healthy engagement
    eng_ratio = healthy_eng / max(avg_engagement_rate, 0.01)
    eng_ratio = min(eng_ratio, 3.0)  # cap

    raw_score = (freq_ratio * eng_ratio - 1.0) * 25.0  # centre around 0, scale
    score = max(0.0, min(100.0, raw_score))

    # ── Risk classification ───────────────────────────────────────────────────
    if score < 30:
        risk_level = "low"
        recommendation = (
            "You're in a healthy posting rhythm. Keep your current cadence "
            "and focus on quality over frequency."
        )
    elif score < 65:
        risk_level = "medium"
        recommendation = (
            f"Your post frequency is {posts_last_7_days}×/week but engagement is at "
            f"{avg_engagement_rate:.1f}%. Consider reducing posting to 3–4×/week "
            "and spending more time on creative quality."
        )
    else:
        risk_level = "high"
        recommendation = (
            f"High burnout risk detected. You posted {posts_last_7_days}× this week "
            f"with only {avg_engagement_rate:.1f}% avg engagement. "
            "Take a 48-hour content break, audit your top 3 posts, and pivot your hook strategy."
        )

    return BurnoutScore(
        score=round(score, 1),
        posts_last_7_days=posts_last_7_days,
        avg_engagement_rate=round(avg_engagement_rate, 2),
        recommendation=recommendation,
        risk_level=risk_level,
    )
