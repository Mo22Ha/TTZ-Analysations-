"""Run a fixed, entirely synthetic pairwise-voting example from the repo root."""

import numpy as np

from pairwise_methods import (audit, binomial_summary, fit_bradley_terry,
                              predict_win, resolve_votes)


def synthetic_rows(seed: int = 2026) -> list[dict[str, object]]:
    rng = np.random.default_rng(seed)
    ability = {1: 0.8, 2: 0.0, 3: -0.5}  # invented for this demonstration
    rows = []
    for a, b, matches in [(1, 2, 36), (2, 3, 20)]:  # pair (1, 3) never observed
        p_a = 1 / (1 + np.exp(-(ability[a] - ability[b])))
        for _ in range(matches):
            rows.append({"item_a": a, "item_b": b,
                         "winner": a if rng.random() < p_a else b})
    rows.extend([
        {"item_a": 1, "item_b": 2, "winner": [1, 2]},   # draw: excluded from no-tie fit
        {"item_a": 2, "item_b": 3, "winner": [2, 2]},   # duplicate: one vote
        {"item_a": 2, "item_b": 3, "winner": [2, 99]},  # contested repair
        {"item_a": 1, "item_b": 3, "winner": 99},       # invalid: excluded
    ])
    return rows


def main() -> None:
    rows = synthetic_rows()
    for repair in (False, True):
        votes = resolve_votes(rows, repair=repair)
        print(f"\nRepair ambiguous list: {repair}; audit: {audit(votes)}")
        for result in binomial_summary(votes):
            print(f"item {result['item']}: {result['wins']}/{result['matches']} wins; "
                  f"p={result['p_value']:.4g}; BH q={result['q_value']:.4g}")
        abilities = fit_bradley_terry(votes)
        print("centered penalized BT abilities:",
              {item: round(value, 3) for item, value in abilities.items()})
        print(f"P(1 beats 3), pair never directly sampled: {predict_win(abilities, 1, 3):.3f}")
    print("\nSynthetic in-sample illustration only: no project data or validation.")


if __name__ == "__main__":
    main()
