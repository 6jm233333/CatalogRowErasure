"""Transcript feasibility and target-informed certificate search."""

from itertools import combinations

from ._validation import _nonnegative_integer


def _table(rows):
    rows = tuple(tuple(row) for row in rows)
    if len(rows) < 2 or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("A block must have at least two rows and a common field count.")
    return rows


def _contradicts(cell, reply):
    return cell is not None and reply is not None and cell != reply


def feasible_rows(display, transcript, allowance=0):
    """Return the row indices compatible with distinct (field, reply) pairs."""
    display = _table(display)
    allowance = _nonnegative_integer(allowance, "allowance")
    observations = {}
    for field, reply in transcript:
        if type(field) is not int or not 0 <= field < len(display[0]):
            raise ValueError("A query field must be a valid field index.")
        if field in observations:
            raise ValueError("Each field may be queried only once.")
        observations[field] = reply
    return tuple(
        i for i, row in enumerate(display)
        if sum(_contradicts(row[field], reply)
               for field, reply in observations.items()) <= allowance
    )


def native_certificates(display, replies, budget, substitutions=0):
    """Return target-wise indicators for a fixed question set of size at most budget.

    Each target has its own potential reply row. Concrete native replies must
    agree with the corresponding concrete target cells. A positive substitution
    budget asks for a guarantee against that many altered concrete answers.
    """
    display, replies = _table(display), _table(replies)
    budget = _nonnegative_integer(budget, "budget")
    hits = 2 * _nonnegative_integer(substitutions, "substitutions") + 1
    if len(replies) != len(display) or len(replies[0]) != len(display[0]):
        raise ValueError("Display and reply matrices must have the same shape.")

    indicators = []
    for target, answers in enumerate(replies):
        if any(_contradicts(cell, reply) for cell, reply in zip(display[target], answers)):
            raise ValueError("Native replies disagree with a concrete target cell.")
        rival_fields = [
            {field for field, (cell, reply) in enumerate(zip(row, answers))
             if _contradicts(cell, reply)}
            for i, row in enumerate(display) if i != target
        ]
        useful_fields = sorted(set().union(*rival_fields))
        if budget < hits or any(len(fields) < hits for fields in rival_fields):
            indicators.append(False)
            continue
        # Adding truthful questions can only add hits, so the largest allowed
        # useful subset size suffices when checking whether any subset works.
        indicators.append(any(
            all(len(fields.intersection(questions)) >= hits for fields in rival_fields)
            for questions in combinations(useful_fields, min(budget, len(useful_fields)))
        ))
    return tuple(indicators)
