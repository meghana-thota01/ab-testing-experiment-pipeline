import math

from analysis.power import minimum_detectable_effect, sample_size_per_group


def textbook_sample_size(p1, p2, z_alpha=1.959964, z_power=0.841621):
    """The classic hand formula for two proportions, used as an independent check."""
    variance = p1 * (1 - p1) + p2 * (1 - p2)
    return (z_alpha + z_power) ** 2 * variance / (p1 - p2) ** 2


def test_sample_size_matches_textbook_formula():
    ours = sample_size_per_group(baseline=0.20, mde=0.02)
    textbook = textbook_sample_size(0.20, 0.18)
    assert abs(ours - textbook) / textbook < 0.02  # within 2%


def test_smaller_effects_need_more_players():
    assert sample_size_per_group(0.19, 0.005) > sample_size_per_group(0.19, 0.01)


def test_mde_and_sample_size_are_inverses():
    n = sample_size_per_group(0.19, 0.01)
    assert math.isclose(minimum_detectable_effect(0.19, n), 0.01, rel_tol=0.01)
