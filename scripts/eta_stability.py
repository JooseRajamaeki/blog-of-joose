"""Plot the ETA trajectory of a single task under a stable and an unstable plan.

Every optimization run recomputes the ETA. Under an unstable plan the ETA jumps
from run to run, while under a stable plan it drifts smoothly towards the actual
arrival. Both trajectories can be honest at every instant and both end at the
same actual arrival, yet only one of them is something you can plan around.
"""

import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

actual_arrival = 1.0
t = np.linspace(0, 1, 2000)

# Stable plan: a smooth drift that converges on the actual arrival.
stable = actual_arrival + 0.12 * (1 - t) ** 1.5 * np.cos(2.2 * t)

# Unstable plan: each optimization run produces a fresh ETA, and the jumps
# shrink only as the remaining route gets shorter.
runs = np.linspace(0, 1, 16, endpoint=False)
jumps = actual_arrival + (1 - runs) * rng.normal(0, 0.22, size=runs.size)
unstable = jumps[np.searchsorted(runs, t, side="right") - 1]
unstable[-1] = actual_arrival

fig, ax = plt.subplots(figsize=(6, 3.5))

ax.axhline(
    actual_arrival,
    color="grey",
    linewidth=1.5,
    linestyle="--",
    label="Actual arrival",
)
ax.plot(t, unstable, color="tab:red", linewidth=1.5, label="Unstable plan")
ax.plot(t, stable, color="tab:blue", linewidth=1.5, label="Stable plan")

ax.set_xlabel("Time when the ETA is computed")
ax.set_ylabel("ETA")
ax.set_xlim(0, 1)
ax.set_xticks([])
ax.set_yticks([])
for spine in ax.spines.values():
    spine.set_visible(False)
ax.legend(loc="upper right")

fig.tight_layout()
fig.savefig("images/eta_stability.png", dpi=150)
