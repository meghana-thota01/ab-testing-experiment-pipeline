"""Power analysis for comparing two proportions (e.g. retention rates).

Uses statsmodels with Cohen's h, the standard effect size for proportions.
"""
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize


def sample_size_per_group(baseline, mde, alpha=0.05, power=0.80):
    """How many players each group needs to reliably detect a change of `mde`.

    baseline: current rate, e.g. 0.19 for 19%
    mde: smallest change worth detecting, in absolute terms (0.01 = 1 point)
    """
    effect = proportion_effectsize(baseline, baseline - mde)
    n = NormalIndPower().solve_power(
        effect_size=abs(effect), alpha=alpha, power=power,
        ratio=1.0, alternative="two-sided",
    )
    return int(-(-n // 1))  # round up: you can't have part of a player


def minimum_detectable_effect(baseline, n_per_group, alpha=0.05, power=0.80):
    """Smallest change (absolute, e.g. 0.01 = 1 point) detectable with `n_per_group` players."""
    low, high = 1e-6, baseline  # search for the mde whose required n equals n_per_group
    for _ in range(100):
        mid = (low + high) / 2
        if sample_size_per_group(baseline, mid, alpha, power) > n_per_group:
            low = mid
        else:
            high = mid
    return high
