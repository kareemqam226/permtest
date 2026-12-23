"""B5 numbers on two years of NQ daily bars."""
import json

import permtest

WINDOWS = [5, 10, 15, 20, 30, 40, 50, 75, 100, 150]


def main():
    days = permtest.load("data/nq_daily.csv")
    closes = [d.close for d in days]
    rets = permtest.daily_returns(days)
    result = permtest.permutation_test(rets, closes, WINDOWS, iterations=500, seed=0)
    result.update({"source": "data/nq_daily.csv", "days": len(days),
                   "first_date": days[0].date, "last_date": days[-1].date})
    with open("results.json", "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)

    print(f"{len(days)} days, {days[0].date} to {days[-1].date}, {result['settings']} settings")
    print(f"best setting: SMA {result['best_setting']['window']}, "
          f"{'long/short' if result['best_setting']['long_short'] else 'long only'}")
    print(f"best mean {result['best_mean_bps_per_day']} bp per day "
          f"({result['best_annualised_pct']}% annualised)")
    print(f"permutation p-value {result['p_value']} over {result['iterations']} shuffles")
    print(f"shuffled best: median {result['permuted_max_median_bps']} bp, "
          f"95th pct {result['permuted_max_p95_bps']} bp")
    print(f"profitable settings: {result['profitable_settings_real']} of {result['settings']} real, "
          f"median {result['profitable_settings_permuted_median']} of {result['settings']} shuffled")
    print("grid (bp per day):")
    for k, v in result["all_scores_bps"].items():
        print(f"  {k:<12}{v:>8.2f}")


if __name__ == "__main__":
    main()
