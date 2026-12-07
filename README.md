# CatalogRowErasure

A Python toolkit for checking whether a set of replies uniquely identifies a record in a catalog. It also computes how often records can still be identified when some rows are hidden.

## Quick start

Requires Python 3.10 or later. No third-party dependencies. Run from the repository root:

```bash
python -B -m examples.coverage_demo
python -B -m unittest discover -s tests -v
```

The demo uses three synthetic records to show how additional visibility counts narrow the coverage bounds.

## Functions

Import these functions from `catalog`:

- `feasible_rows`: Find records consistent with the replies received so far, allowing a specified number of discrepancies.
- `native_certificates`: Check which targets can be uniquely identified within a fixed question budget.
- `marginal_bounds`: Compute sharp coverage bounds from per-row erasure rates without assuming independent erasures.
- `finite_nonempty_bounds`: Compute coverage bounds from a fixed number of displays, each with at least one visible row.
- `size_log_bounds`: Refine coverage bounds using counts of displays with zero or one hidden row.
- `coverage_from_counts`: Compute exact coverage using the count of fully visible displays and the count for each row hidden on its own.

## Input conventions

- Row and field indices start at zero. Use `None` for a blank field or an unavailable reply.
- Hiding a row removes its displayed values, not its identity from the candidate set. The candidate set and potential replies stay fixed across displays, and targets in the same block share a display distribution.
- For request-weighted coverage, assign each row its request probability if it can be certified on the intact display, or zero otherwise. Keep zero-weight rows in the input: they can still be alternatives to other targets.
- Coverage functions return exact `Fraction` values. To report retention among targets certifiable on the intact display, divide by the sum of the weights if it is positive.
