"""A synthetic three-row block with a fixed set of potential replies."""

from fractions import Fraction

from catalog import (
    coverage_from_counts,
    finite_nonempty_bounds,
    marginal_bounds,
    native_certificates,
    size_log_bounds,
)


def main():
    display = (("amber", "round"), ("blue", "round"), ("amber", "square"))
    replies = display
    prior = (Fraction(6, 10), Fraction(3, 10), Fraction(1, 10))
    native = native_certificates(display, replies, budget=2)
    weights = tuple(p * eligible for p, eligible in zip(prior, native))

    masks = ((), (), (0,), (0, 1), (0, 2), (1, 2))
    displays = len(masks)
    counts = tuple(sum(i in mask for mask in masks) for i in range(len(display)))
    intact = masks.count(())
    singletons = tuple(masks.count((i,)) for i in range(len(display)))
    rates = tuple(Fraction(count, displays) for count in counts)

    intervals = (
        ("Row rates", marginal_bounds(rates, weights)),
        ("Finite nonempty displays", finite_nonempty_bounds(counts, weights, displays)),
        ("Add intact and singleton totals",
         size_log_bounds(counts, weights, displays, intact, sum(singletons))),
    )
    print("Native certificates:", native)
    for label, (lower, upper) in intervals:
        print(f"{label}: {float(lower):.2%} to {float(upper):.2%}")
    coverage = coverage_from_counts(weights, displays, intact, singletons)
    print(f"Add row-specific singleton counts: {float(coverage):.2%}")


if __name__ == "__main__":
    main()
