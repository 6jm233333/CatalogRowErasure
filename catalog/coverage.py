"""Sharp row-erasure bounds and coverage from recorded counts."""

from fractions import Fraction

from ._validation import _nonnegative_integer


def _fraction(value):
    try:
        return Fraction(str(value)) if isinstance(value, float) else Fraction(value)
    except (TypeError, ValueError, OverflowError, ZeroDivisionError) as error:
        raise ValueError("Rates and weights must be finite numbers.") from error


def _weights(values):
    weights = tuple(_fraction(value) for value in values)
    if len(weights) < 2 or any(weight < 0 for weight in weights):
        raise ValueError("Supply a nonnegative weight for each of at least two rows.")
    return weights


def _singleton_score(upper, lower, total, weights, order):
    """Allocate singleton mass or counts within row quotas in the given order."""
    remaining = total - sum(lower)
    score = sum(weight * amount for weight, amount in zip(weights, lower))
    for i in order:
        added = min(upper[i] - lower[i], remaining)
        score += weights[i] * added
        remaining -= added
    return score


def marginal_bounds(rates, weights):
    """Return the sharp lower and upper coverage from row marginals (Theorem 1)."""
    weights = _weights(weights)
    rates = tuple(_fraction(rate) for rate in rates)
    if len(rates) != len(weights) or any(not 0 <= rate <= 1 for rate in rates):
        raise ValueError("Supply one erasure rate in [0, 1] per row.")

    largest, second = sorted(rates, reverse=True)[:2]
    upper = sum(weight * (1 - (second if rate == largest else largest))
                for rate, weight in zip(rates, weights))
    mean = sum(rates)
    if mean <= 1:
        lower = (1 - mean) * sum(weights)
        lower += sum(weight * rate for weight, rate in zip(weights, rates))
    elif mean < 2:
        pair_mass = mean - 1
        singleton_min = tuple(max(0, rate - pair_mass) for rate in rates)
        order = sorted(range(len(weights)), key=weights.__getitem__)
        lower = _singleton_score(rates, singleton_min, 2 - mean, weights, order)
    else:
        lower = Fraction(0)
    return lower, upper


def _counts(values, weights, displays):
    _nonnegative_integer(displays, "displays")
    if displays == 0:
        raise ValueError("At least one display is required.")
    values = tuple(_nonnegative_integer(value, "count") for value in values)
    if len(values) != len(weights) or any(value > displays for value in values):
        raise ValueError("Supply one valid count per row.")
    return values


def coverage_from_counts(weights, displays, intact, singletons):
    """Evaluate Eq. (2) on equally likely displays using row-specific counts."""
    weights = _weights(weights)
    singletons = _counts(singletons, weights, displays)
    intact = _nonnegative_integer(intact, "intact")
    if intact + sum(singletons) > displays:
        raise ValueError("Intact and singleton counts exceed the number of displays.")
    score = intact * sum(weights) + sum(w * count for w, count in zip(weights, singletons))
    return score / displays


def _nonempty_quotas(counts, weights, displays):
    counts = _counts(counts, weights, displays)
    if sum(counts) > (len(counts) - 1) * displays:
        raise ValueError("Row counts require at least one fully erased display.")
    return counts


def finite_nonempty_bounds(counts, weights, displays):
    """Return sharp extrema for equally likely displays with at least one visible row."""
    weights = _weights(weights)
    counts = _nonempty_quotas(counts, weights, displays)
    lower, _ = marginal_bounds((Fraction(c, displays) for c in counts), weights)
    order = sorted(range(len(weights)), key=weights.__getitem__, reverse=True)
    total, total_weight = sum(counts), sum(weights)

    upper = Fraction(0)
    for residual in range(displays + 1):
        singleton_min = tuple(max(0, count - residual) for count in counts)
        first = max(sum(singleton_min), total - (len(counts) - 1) * residual)
        last = min(displays - residual, total - 2 * residual)
        if first <= last:
            # At fixed residual count, an extra singleton replaces an intact
            # display and cannot increase coverage.
            score = (displays - residual - first) * total_weight
            score += _singleton_score(counts, singleton_min, first, weights, order)
            upper = max(upper, score / displays)
    return lower, upper


def size_log_bounds(counts, weights, displays, intact, singleton_total):
    """Add intact and total singleton counts to the finite nonempty constraints."""
    weights = _weights(weights)
    counts = _nonempty_quotas(counts, weights, displays)
    intact = _nonnegative_integer(intact, "intact")
    singleton_total = _nonnegative_integer(singleton_total, "singleton_total")
    residual = displays - intact - singleton_total
    residual_erasures = sum(counts) - singleton_total
    singleton_min = tuple(max(0, count - residual) for count in counts)
    if (residual < 0
            or not 2 * residual <= residual_erasures <= (len(counts) - 1) * residual
            or not sum(singleton_min) <= singleton_total <= sum(counts)):
        raise ValueError("The row counts and size totals cannot coexist.")

    ascending = sorted(range(len(weights)), key=weights.__getitem__)
    base = intact * sum(weights)
    return tuple(
        (base + _singleton_score(counts, singleton_min, singleton_total, weights, order)) / displays
        for order in (ascending, reversed(ascending))
    )
