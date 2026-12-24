import numpy as np
import pandas as pd


def cvar(values, alpha=0.95):

    values = np.sort(
        np.asarray(values, dtype=float)
    )[::-1]

    if (
        values.size == 0
        or not np.isfinite(values).all()
        or not 0 < alpha < 1
    ):
        raise ValueError("Invalid CVaR inputs")

    # Fractional weighting handles non-integer
    # empirical tail sizes and tied outcomes.
    mass = (1 - alpha) * len(values)

    whole = int(np.floor(mass))
    fraction = mass - whole

    total = values[:whole].sum()

    if fraction > 0:
        total += fraction * values[whole]

    return float(total / mass)


def summarize(simulation):

    rows = []

    baseline = simulation["policies"][
        "R76-00-NONE"
    ]["mean_delay"]

    for policy_id, result in (
        simulation["policies"].items()
    ):

        values = result["mean_delay"]

        n = len(values)

        mean = float(values.mean())

        sd = (
            float(values.std(ddof=1))
            if n > 1 else 0.0
        )

        se = sd / np.sqrt(n)

        paired = baseline - values

        paired_se = (
            paired.std(ddof=1) / np.sqrt(n)
            if n > 1 else 0.0
        )

        rows.append({
            "Policy": policy_id,
            "Replications": n,
            "Expected_Mean_Delay_Hours": mean,
            "SD_Mean_Delay_Hours": sd,
            "P50_Mean_Delay_Hours":
                np.quantile(values, 0.50),
            "P90_Mean_Delay_Hours":
                np.quantile(values, 0.90),
            "P95_Mean_Delay_Hours":
                np.quantile(values, 0.95),
            "CVaR95_Mean_Delay_Hours":
                cvar(values),
            "Expected_Maximum_Delay_Hours":
                result["maximum_delay"].mean(),
            "Expected_Call_Share_Over24h_Pct":
                result["share_over_24h"].mean() * 100,
            "Mean_Recovery_Credit_Hours":
                result["mean_recovered"].mean(),
            "MC_Standard_Error_Hours": se,
            "MC_CI95_Lower_Hours":
                max(0, mean - 1.96 * se),
            "MC_CI95_Upper_Hours":
                mean + 1.96 * se,
            "Paired_Benefit_Hours":
                paired.mean(),
            "Paired_Benefit_MC_SE_Hours":
                paired_se,
            "Reduction_Pct": (
                paired.mean() / baseline.mean() * 100
                if baseline.mean() > 0
                else 0.0
            ),
        })

    return pd.DataFrame(rows)
