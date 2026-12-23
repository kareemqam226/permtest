"""How many 'profitable' settings a grid finds by chance (B5).

Score a grid of moving-average rules on real daily bars, then score the same
grid on returns shuffled in time. Shuffling keeps the distribution of daily
returns and destroys the order, so any edge the best setting shows on the real
series has to beat what the same grid finds on noise.
"""
from __future__ import annotations

import csv
import random
import statistics
from dataclasses import dataclass


@dataclass(frozen=True)
class Day:
    date: str
    close: float


def load(path: str) -> list[Day]:
    out = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out.append(Day(row["date"], float(row["close"])))
    out.sort(key=lambda d: d.date)
    return out


def daily_returns(days: list[Day]) -> list[float]:
    return [cur.close / prev.close - 1.0 if prev.close else 0.0
            for prev, cur in zip(days, days[1:])]


def rule_returns(returns, closes, window: int, long_short: bool):
    """Signal at day i uses closes up to i and is applied to the next return."""
    out = []
    for i in range(window, len(returns) - 1):
        sma = statistics.fmean(closes[i - window + 1:i + 1])
        signal = 1.0 if closes[i] > sma else (-1.0 if long_short else 0.0)
        out.append(signal * returns[i + 1])
    return out


def grid(returns, closes, windows, long_short_options=(False, True)):
    out = {}
    for w in windows:
        for ls in long_short_options:
            vals = rule_returns(returns, closes, w, ls)
            out[(w, ls)] = statistics.fmean(vals) if vals else 0.0
    return out


def permutation_test(returns, closes, windows, iterations: int = 500, seed: int = 0):
    real = grid(returns, closes, windows)
    best_key = max(real, key=lambda k: real[k])
    best = real[best_key]
    rng = random.Random(seed)
    maxima, profitable = [], []
    for _ in range(iterations):
        sample = returns[:]
        rng.shuffle(sample)
        scores = grid(sample, closes, windows)
        maxima.append(max(scores.values()))
        profitable.append(sum(1 for v in scores.values() if v > 0))
    maxima.sort()
    p = sum(1 for m in maxima if m >= best) / len(maxima)
    return {
        "windows": windows,
        "settings": len(real),
        "best_setting": {"window": best_key[0], "long_short": best_key[1]},
        "best_mean_bps_per_day": round(10_000 * best, 2),
        "best_annualised_pct": round(100 * ((1 + best) ** 252 - 1), 1),
        "iterations": iterations,
        "p_value": round(p, 3),
        "permuted_max_median_bps": round(10_000 * maxima[len(maxima) // 2], 2),
        "permuted_max_p95_bps": round(10_000 * maxima[int(0.95 * len(maxima))], 2),
        "profitable_settings_real": sum(1 for v in real.values() if v > 0),
        "profitable_settings_permuted_median": statistics.median(profitable),
        "all_scores_bps": {f"sma{k[0]}_{'ls' if k[1] else 'long'}": round(10_000 * v, 2)
                           for k, v in sorted(real.items())},
    }
