# RF Matching Monte Carlo Yield Analysis: LTspice + Python

Yield analysis of the 100 MHz L-network that matches a 20 + j15 Ω load to 50 Ω. 10,000 random builds with component tolerances and real component losses.

## Python results
![LTspice Monte Carlo](ltspice_mc.png.png)

## LTspice Monte Carlo (100 random builds)
![LTspice Monte Carlo](ltspice_mc.png.png)

## Setup
- Cp = 39 pF (±5%), Ls = 15.1 nH (±10%), load R = 20 Ω and L = 23.87 nH (both ±10%)
- Real losses: inductor Q = 50, capacitor Q = 200
- Spec: return loss ≥ 25 dB at 100 MHz (VSWR ≤ 1.12)

## Summary
- **Problem:** Component tolerances make every manufactured match circuit different. A nominal design says nothing about how many builds will pass.
- **Result:** The nominal design reaches 43.9 dB return loss (98.5% of the power delivered, with real component losses). Over 10,000 random builds the mean is 29.5 dB, the worst case is 20.2 dB, and the **yield at a 25 dB spec is 82.1%**. The yield falls to 38.3% at a 30 dB spec.
- **Sensitivity:** Load resistance tolerance is the dominant factor (5th-percentile return loss 26.4 dB), followed by load inductance (28.7 dB), the capacitor (29.8 dB) and the inductor (32.1 dB). Tightening component tolerances helps less than reducing the load's variation, which is why plasma systems use tunable matching networks.

## Files
- `matched_mc.asc`: LTspice circuit with `mc()` tolerances and a `.step` Monte Carlo run
- `monte_carlo.py`: Python Monte Carlo simulation and plots

## How to run
Install the libraries with `pip install numpy matplotlib`, then run `python monte_carlo.py`.
