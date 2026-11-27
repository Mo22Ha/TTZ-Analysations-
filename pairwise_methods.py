"""Small, data-free demonstration of methods explored in the TTZ notebooks.

This module does not connect to a database or reproduce project results.
Each row represents ONE comparison, including rows with repeated winner IDs.
"""

from collections import Counter, defaultdict
from dataclasses import dataclass
from numbers import Integral
from typing import Iterable, Mapping

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import binomtest


@dataclass(frozen=True)
class ResolvedVote:
    item_a: int
    item_b: int
    winner: int | None
    status: str


def _is_item(value: object) -> bool:
    return isinstance(value, Integral) and not isinstance(value, bool)


def resolve_vote(row: Mapping[str, object], *, repair: bool = False) -> ResolvedVote:
    """Classify a vote without silently changing the number of comparisons.

    `repair=True` accepts a two-element winner list with exactly one participant
    and one unrelated ID. This is a contestable assumption, so compare both modes.
    A list [a, a] is one vote, not two independent observations.
    """
    a, b, raw = row["item_a"], row["item_b"], row["winner"]
    if not (_is_item(a) and _is_item(b)) or a == b:
        raise ValueError("item_a and item_b must be distinct integer IDs")

    if _is_item(raw):
        return ResolvedVote(a, b, raw, "accepted") if raw in (a, b) else ResolvedVote(a, b, None, "excluded")

    if not isinstance(raw, (list, tuple)) or not all(_is_item(x) for x in raw):
        return ResolvedVote(a, b, None, "excluded")
    if len(raw) == 1 and raw[0] in (a, b):
        return ResolvedVote(a, b, raw[0], "accepted")
    if len(raw) == 2 and set(raw) == {a, b}:
        return ResolvedVote(a, b, None, "draw")
    if len(raw) == 2 and raw[0] == raw[1] and raw[0] in (a, b):
        return ResolvedVote(a, b, raw[0], "deduplicated")
    if len(raw) == 2 and repair:
        participants = [x for x in raw if x in (a, b)]
        if len(participants) == 1:
            return ResolvedVote(a, b, participants[0], "repaired")
    return ResolvedVote(a, b, None, "excluded")


def resolve_votes(rows: Iterable[Mapping[str, object]], *, repair: bool = False) -> list[ResolvedVote]:
    return [resolve_vote(row, repair=repair) for row in rows]


def audit(votes: Iterable[ResolvedVote]) -> dict[str, int]:
    return dict(Counter(vote.status for vote in votes))


def count_wins(votes: Iterable[ResolvedVote]) -> dict[int, tuple[int, int]]:
    """Return {item: (wins, matches)} for non-draw, usable records only."""
    wins: Counter[int] = Counter()
    matches: Counter[int] = Counter()
    for vote in votes:
        if vote.winner is None:
            continue
        matches[vote.item_a] += 1
        matches[vote.item_b] += 1
        wins[vote.winner] += 1
    return {item: (wins[item], matches[item]) for item in sorted(matches)}


def bh_adjust(p_values: Iterable[float]) -> list[float]:
    """Benjamini-Hochberg adjusted p-values in original input order."""
    values = np.asarray(list(p_values), dtype=float)
    if values.size == 0:
        return []
    if not np.all(np.isfinite(values)) or np.any((values < 0) | (values > 1)):
        raise ValueError("p-values must be finite and between 0 and 1")
    order = np.argsort(values, kind="stable")
    ranks = np.arange(1, len(values) + 1)
    adjusted_sorted = np.minimum.accumulate((values[order] * len(values) / ranks)[::-1])[::-1]
    adjusted = np.empty_like(values)
    adjusted[order] = np.minimum(1, adjusted_sorted)
    return adjusted.tolist()


def binomial_summary(votes: Iterable[ResolvedVote], *, alpha: float = 0.05) -> list[dict[str, float | int | bool]]:
    """Two-sided exact tests against 0.5, with BH adjustment across items.

    The itemwise null ignores opponent strength and repeated-voter dependence.
    The adjusted p-values do not cure those modeling assumptions.
    """
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between 0 and 1")
    rows = []
    for item, (wins, matches) in count_wins(votes).items():
        rows.append({"item": item, "wins": wins, "matches": matches,
                     "win_rate": wins / matches,
                     "p_value": float(binomtest(wins, matches, 0.5, alternative="two-sided").pvalue)})
    for row, q_value in zip(rows, bh_adjust(row["p_value"] for row in rows)):
        row["q_value"] = q_value
        row["significant_bh"] = q_value <= alpha
    return rows


def _connected(items: list[int], edges: list[tuple[int, int]]) -> bool:
    graph: dict[int, set[int]] = defaultdict(set)
    for a, b in edges:
        graph[a].add(b)
        graph[b].add(a)
    seen = {items[0]}
    frontier = [items[0]]
    while frontier:
        for other in graph[frontier.pop()] - seen:
            seen.add(other)
            frontier.append(other)
    return len(seen) == len(items)


def fit_bradley_terry(votes: Iterable[ResolvedVote], *, l2: float = 0.5) -> dict[int, float]:
    """Fit centered Bradley-Terry abilities with an L2 penalty.

    This is penalized likelihood on a connected graph, not a posterior or a
    quantified uncertainty interval. Only usable, non-draw votes contribute.
    """
    if not np.isfinite(l2) or l2 <= 0:
        raise ValueError("l2 must be positive to stabilize separated examples")
    usable = [vote for vote in votes if vote.winner is not None]
    items = sorted({x for vote in usable for x in (vote.item_a, vote.item_b)})
    if len(items) < 2 or not _connected(items, [(v.item_a, v.item_b) for v in usable]):
        raise ValueError("usable comparisons must connect at least two items")
    position = {item: i for i, item in enumerate(items)}
    a_idx = np.asarray([position[v.item_a] for v in usable], dtype=int)
    b_idx = np.asarray([position[v.item_b] for v in usable], dtype=int)
    y = np.asarray([v.winner == v.item_a for v in usable], dtype=float)

    def objective(free: np.ndarray) -> tuple[float, np.ndarray]:
        beta = np.r_[free, -np.sum(free)]  # exact sum-to-zero constraint
        delta = beta[a_idx] - beta[b_idx]
        loss = np.logaddexp(0, delta).sum() - y @ delta + 0.5 * l2 * (beta @ beta)
        error = expit(delta) - y
        gradient = l2 * beta
        np.add.at(gradient, a_idx, error)
        np.add.at(gradient, b_idx, -error)
        return float(loss), gradient[:-1] - gradient[-1]

    fit = minimize(objective, np.zeros(len(items) - 1), jac=True, method="L-BFGS-B",
                   options={"ftol": 1e-12, "gtol": 1e-8, "maxiter": 10000})
    if not fit.success:
        raise RuntimeError(f"Bradley-Terry optimizer did not converge: {fit.message}")
    beta = np.r_[fit.x, -np.sum(fit.x)]
    return {item: float(value) for item, value in zip(items, beta)}


def predict_win(abilities: Mapping[int, float], item_a: int, item_b: int) -> float:
    """Model-based probability for item_a over item_b; not calibrated by this demo."""
    return float(expit(abilities[item_a] - abilities[item_b]))
