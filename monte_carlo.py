import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)  # fixed seed: same results every run

# ---------- Nominal design (from Project 1) ----------
Z0 = 50.0
f0 = 100e6
Cp0 = 39e-12      # shunt capacitor
Ls0 = 15.1e-9     # series inductor
R0 = 20.0         # load resistance
Ll0 = 23.87e-9    # load inductance (j15 ohm at 100 MHz)

# ---------- Tolerances (uniform, +/-) and component losses ----------
TOL_C = 0.05      # capacitor +/-5%
TOL_L = 0.10      # inductor +/-10%
TOL_LOAD = 0.10   # load R and L vary +/-10%
Q_L = 50.0        # inductor Q at 100 MHz
Q_C = 200.0       # capacitor Q at 100 MHz

N = 10000         # number of random builds
RL_SPEC = 25.0    # pass if return loss >= 25 dB (VSWR <= 1.12)


def rand(nominal, tol, size):
    """Uniform random value in nominal * (1 +/- tol)."""
    return nominal * (1 + tol * rng.uniform(-1, 1, size))


def analyze(f, Cp, Ls, R, Ll):
    """Return (return loss in dB, fraction of available power delivered to load)."""
    w = 2 * np.pi * f
    w0 = 2 * np.pi * f0
    r_ls = w0 * Ls / Q_L                   # inductor series loss resistance
    esr = 1 / (w0 * Cp * Q_C)              # capacitor ESR
    z_branch = 1j * w * Ls + r_ls + R + 1j * w * Ll
    y_cap = 1 / (esr + 1 / (1j * w * Cp))
    z_in = 1 / (1 / z_branch + y_cap)
    gamma = (z_in - Z0) / (z_in + Z0)
    rl = -20 * np.log10(np.clip(np.abs(gamma), 1e-12, 1.0))
    v_in = z_in / (Z0 + z_in)              # source Vs = 1 V behind Z0
    i_br = v_in / z_branch
    p_load = 0.5 * np.abs(i_br) ** 2 * R
    p_avail = 1 / (8 * Z0)
    return rl, p_load / p_avail


# ---------- Nominal build ----------
nom_rl, nom_eff = analyze(f0, Cp0, Ls0, R0, Ll0)

# ---------- Monte Carlo at 100 MHz ----------
Cp = rand(Cp0, TOL_C, N)
Ls = rand(Ls0, TOL_L, N)
R = rand(R0, TOL_LOAD, N)
Ll = rand(Ll0, TOL_LOAD, N)
rl, eff = analyze(f0, Cp, Ls, R, Ll)
yield_pct = np.mean(rl >= RL_SPEC) * 100

print("=== Nominal build (no tolerance) ===")
print(f"Return loss: {nom_rl:.1f} dB | Power delivered: {nom_eff*100:.1f} %")

print(f"\n=== Monte Carlo: {N} random builds at 100 MHz ===")
print(f"Mean return loss: {rl.mean():.1f} dB | 5th percentile: "
      f"{np.percentile(rl, 5):.1f} dB | worst: {rl.min():.1f} dB")
print(f"Power delivered: mean {eff.mean()*100:.1f} % | worst {eff.min()*100:.1f} %")
print(f"YIELD (return loss >= {RL_SPEC:.0f} dB): {yield_pct:.1f} %")

print("\n=== Yield vs specification ===")
for spec in (15, 20, 25, 30):
    print(f"Return loss >= {spec} dB: {np.mean(rl >= spec) * 100:.1f} %")

print("\n=== Which tolerance matters most? (5th percentile return loss) ===")
cases = {
    "Capacitor only (+/-5%)": (Cp, Ls0, R0, Ll0),
    "Inductor only (+/-10%)": (Cp0, Ls, R0, Ll0),
    "Load resistance only (+/-10%)": (Cp0, Ls0, R, Ll0),
    "Load inductance only (+/-10%)": (Cp0, Ls0, R0, Ll),
}
for name, args in cases.items():
    r, _ = analyze(f0, *args)
    print(f"{name}: {np.percentile(r, 5):.1f} dB")

# ---------- Plots ----------
M = 200
fs = np.linspace(50e6, 200e6, 400)
rl_f, _ = analyze(fs,
                  rand(Cp0, TOL_C, (M, 1)), rand(Ls0, TOL_L, (M, 1)),
                  rand(R0, TOL_LOAD, (M, 1)), rand(Ll0, TOL_LOAD, (M, 1)))
rl_nom_f, _ = analyze(fs, Cp0, Ls0, R0, Ll0)

fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15, 4.5))

ax1.plot(fs / 1e6, rl_f.T, color="tab:blue", alpha=0.08)
ax1.plot(fs / 1e6, rl_nom_f, color="k", lw=2, label="Nominal")
ax1.axhline(RL_SPEC, color="r", ls="--", label=f"Spec {RL_SPEC:.0f} dB")
ax1.axvline(100, color="gray", ls=":")
ax1.set_ylim(0, 50)
ax1.set_xlabel("Frequency (MHz)")
ax1.set_ylabel("Return loss (dB)")
ax1.set_title(f"{M} random builds vs frequency")
ax1.grid(True, alpha=0.3)
ax1.legend()

ax2.hist(rl, bins=60, color="tab:blue", alpha=0.8)
ax2.axvline(RL_SPEC, color="r", ls="--")
ax2.set_xlabel("Return loss at 100 MHz (dB)")
ax2.set_ylabel("Number of builds")
ax2.set_title(f"{N} builds: yield = {yield_pct:.1f} %")
ax2.grid(True, alpha=0.3)

specs = np.linspace(10, 45, 200)
ax3.plot(specs, [np.mean(rl >= s) * 100 for s in specs])
ax3.axvline(RL_SPEC, color="r", ls="--")
ax3.set_xlabel("Required return loss (dB)")
ax3.set_ylabel("Yield (%)")
ax3.set_title("Yield vs specification")
ax3.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig("mc_plot.png", dpi=200)
plt.show()