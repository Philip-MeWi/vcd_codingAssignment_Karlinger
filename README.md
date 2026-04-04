# Tyre Force Calculation using the Pacejka Magic Formula (1987)

## Author-Information

Philip Karlinger
Student ID: S2510710022

## The Project Goals and Description

This project implements the **Pacejka Magic Formula (1987)** for tyre force modelling in vehicle dynamics.
The model is based on the following paper:

Bakker, E., Nyborg, L., Pacejka, H. B.
*Tyre Modelling for Use in Vehicle Dynamics Studies*, SAE Transactions, 1987.

It computes the following:
* **Lateral force (Fy)** --> side force
* **Longitudinal force (Fx)** --> brake/traction force

computed as functions of:
* Slip angle (α) in degrees
* Longitudinal slip (κ) in range 0–100%
* Vertical load (Fz) derived from vehicle mass

## The Model Implementation

The Magic Formula is implemented in the program according to Pacejka:

F = D · sin(C · arctan(Bx − E(Bx − arctan(Bx)))) + Sv

where:

* B, C, D, E, Sh, Sv are computed from tyre coefficients
* Coefficients are stored in a JSON file (Table 1 to 3 from the paper - table 1 isnt used)

## The required Input Parameters

The program requires the following arguments (if not given the software uses default values):

| Parameter          | Unit | Description               |
| ------------------ | ---- | ------------------------- |
| `--mass` / `--weight` | kg   | Vehicle mass              |
| `--mu`             | 1    | Base friction coefficient |
| `--slip` / `--slip_angle` | °    | Slip angle α              |

Optional Parameters for more realistic calculations:

* `--mu_lat` → lateral friction coefficient
* `--mu_long` → longitudinal friction coefficient

---

## Example call for the calculations:
```bash
python 00_scripts/S2510710022_main.py --slip 17 --weight 2600 --mu 0.8
```

### General usage:
```bash
python 00_scripts/S2510710022_main.py [--weight WEIGHT] [--mu MU] [--slip SLIP] [--mu_lat MU_LAT] [--mu_long MU_LONG]
```


## Results the program gives:

The program generates plots of:

### 1. Lateral force (Fy)
### 2. Longitudinal / brake force (Fx)

Both plotted over:

* Longitudinal slip κ (0–100%)

for the input slip angle (α)

Output file:

```
09_results/tyre_forces_plot.png
```


## Assumptions taken in the code

* Equal load distribution over 4 wheels
* Vertical force: Fz = m·g / 4
* No combined slip coupling effects
* Constant friction coefficient
* No camber angle considered


## Physical Meaning of Inputs

* **Slip angle (α):** lateral tire deformation angle
* **Longitudinal slip (κ):** normalized wheel slip (0–100%)
* **Fy:** lateral (cornering) force
* **Fx:** longitudinal (braking/traction) force

## Disclaimer

Code formatting and documentation comments were generated with AI assistance (GitHub Copilot) to improve code readability and maintainability.

## Project Structure
```
project/
├── 00_scripts/
│   ├── S2510710022_main.py      # Main entry point
│   └── magic_formula.py         # Pacejka tyre model implementation
├── 01_coding_guidelines/
│   └── googlePyLintSettings.cfg # Pylint configuration
├── 09_results/
│   └── tyre_forces_plot.png     # Generated output plots
├── data/
│   └── tyre_model.json          # Tyre coefficients from Pacejka paper
├── README.md
└── LICENSE
```
│── magic_formula.py
│── data/
│   └── tyre_model.json
│── 09_results/
│   └── tyre_forces_plot.png
│── README.md