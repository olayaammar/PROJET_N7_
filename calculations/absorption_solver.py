import numpy as np


def solve_absorption(y0, G, L, m, ytarget, mode="cross", max_stages=50):

    y0 = float(np.clip(y0, 1e-6, 0.999999))
    ytarget = float(np.clip(ytarget, 1e-6, 0.999999))

    m = float(max(m, 1e-6))
    G = float(max(G, 1e-6))
    L = float(max(L, 1e-6))

    ratio = L / G

    # ---------- equilibrium line ----------
    x_limit = max(y0/m, ytarget/m) * 1.2

    eq_x = np.linspace(0, x_limit, 200)
    eq_y = m * eq_x

    # ---------- operating line ----------
    op_x = np.linspace(0, x_limit, 200)

    if mode == "counter":
        op_y = ratio * op_x + ytarget

    elif mode == "co":
        op_y = ratio * op_x + y0

    else:
        op_y = ratio * op_x + y0

    # ---------- stage computation ----------
    stair_x = []
    stair_y = []

    stage_details = []

    stage = 0

    # convert mole fraction → molar ratio
    Y = y0/(1-y0)
    Ytarget = ytarget/(1-ytarget)

    stair_x.append(0)
    stair_y.append(Y)

    # absorption factor
    A = L/(m*G)

    while Y > Ytarget and stage < max_stages:

        if mode == "cross":

            # correct cross-flow relation
            Y_next = Y/(1 + A)
            X_next = Y_next/m

        elif mode == "co":

            Y_next = Y - (L/G)*(Y/m)
            X_next = Y_next/m

        else:  # counter-current

            X_next = Y/m
            Y_next = ratio*X_next + ytarget

        stair_x.append(X_next)
        stair_y.append(Y_next)

        stage += 1

        stage_details.append({
            "stage": stage,
            "X": X_next,
            "Y": Y_next
        })

        Y = Y_next

    return (
        eq_x.tolist(),
        eq_y.tolist(),
        op_x.tolist(),
        op_y.tolist(),
        stair_x,
        stair_y,
        stage,
        stage_details,
        ratio
    )


# ---------- sensitivity analysis ----------

def sensitivity_analysis(y0, ytarget, m, ratios=None, mode="cross"):

    if ratios is None:
        ratios = np.linspace(0.1, 5.0, 80)

    stage_counts = []

    for r in ratios:

        _, _, _, _, _, _, nstages, _, _ = solve_absorption(
            y0=y0,
            G=1,
            L=r,
            m=m,
            ytarget=ytarget,
            mode=mode
        )

        stage_counts.append(int(nstages))

    return ratios.tolist(), stage_counts