"""Tyre force plotting entrypoint using Pacejka Magic Formula (1987).

This module computes lateral and longitudinal tyre forces for a vehicle
with a specified mass, friction coefficient, and slip angle. The results
are saved as a PNG image in the project "09_results" folder.

References:
- Bakker, E., Nyborg, L., & Pacejka, H. B. (1987).
  Tyre Modelling for Use in Vehicle Dynamics Studies. SAE Transactions.
"""

import argparse  #Parse command-line arguments
import datetime  #Generate timestamps for output filenames
import os  #Handle file paths and directory creation

import matplotlib.pyplot as plt  #Plotting library for visualization
import numpy as np  #Numerical arrays and math operations
from scipy import constants  #Physical constants (e.g., gravity)

from magic_formula import MagicFormula  #Pacejka tyre force model

DEFAULT_KAPPA_POINTS = 300  #Number of longitudinal slip points for force curve
DEFAULT_WHEEL_COUNT = 4  #Standard passenger vehicle wheels
RESULTS_DIR_NAME = "09_results"  #Output directory for plots


def parse_command_line_arguments():
    """Parse command-line arguments for tyre force calculation."""
    parser = argparse.ArgumentParser(
        description=(
            "Calculate tyre lateral (Fy) and longitudinal (Fx) forces using "
            "Pacejka Magic Formula (1987)"
        )
    )

    parser.add_argument(
        "--weight",
        "--mass",
        dest="mass",
        type=float,
        required=True,
        help="Vehicle mass in kilograms [kg]",
    )
    parser.add_argument(
        "--mu",
        type=float,
        required=True,
        help="Friction coefficient (0-1)",
    )
    parser.add_argument(
        "--slip",
        "--slip_angle",
        dest="slip_angle",
        type=float,
        required=True,
        help="Slip angle alpha in degrees [deg]",
    )

    parser.add_argument(
        "--mu_lat",
        type=float,
        default=None,
        help="Optional lateral friction coefficient (default = mu)",
    )
    parser.add_argument(
        "--mu_long",
        type=float,
        default=None,
        help="Optional longitudinal friction coefficient (default = mu)",
    )

    return parser.parse_args()

def get_friction_coefficients(args):
    """Return the lateral and longitudinal friction coefficients."""
    mu_lat = args.mu_lat if args.mu_lat is not None else args.mu
    mu_long = args.mu_long if args.mu_long is not None else args.mu
    return mu_lat, mu_long

def ensure_results_directory():
    """Ensure the results directory exists and return its path."""
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    results_dir = os.path.join(project_root, RESULTS_DIR_NAME)
    os.makedirs(results_dir, exist_ok=True)
    return results_dir

def build_plot_filename(mass, mu, slip_angle):
    """Build the output filename from input parameters."""
    timestamp = datetime.datetime.now().strftime("%y%m%d")
    return (
        f"tyre_forces_w{int(mass)}_mu{mu:.2f}_"
        f"slip{slip_angle:.1f}_{timestamp}.png"
    )

def compute_force_curves(fz_per_wheel, alpha, mu_lat, mu_long, points=DEFAULT_KAPPA_POINTS,):
    """Compute tyre force curves over longitudinal slip values."""
    kappas = np.linspace(0, 100, points)  #Generate kappa range from 0 to 100%
    lateral_forces = []  #Store computed lateral forces Fy
    longitudinal_forces = []  #Store computed longitudinal forces Fx

    for kappa in kappas:  #Loop over each longitudinal slip value
        tyre = MagicFormula(Fz=fz_per_wheel, alpha=alpha, kappa=kappa, mu_lat=mu_lat, mu_long=mu_long) #Create tyre model instance
        lateral_forces.append(tyre.lateral_force())  #Compute and store Fy
        longitudinal_forces.append(tyre.longitudinal_force())  #Compute and store Fx

    return kappas, lateral_forces, longitudinal_forces  #Return force curves

def plot_force_curves(kappas, lateral_forces, longitudinal_forces, alpha):
    """Render the tyre force curves to the current Matplotlib figure."""
    plt.figure(figsize=(10, 6))
    plt.plot(kappas, lateral_forces, label=f"Fy (Side force), α = {alpha:.1f}°")
    plt.plot(kappas, longitudinal_forces, linestyle="--", label=f"Fx (Brake force), α = {alpha:.1f}°",)
    plt.xlabel("Longitudinal slip κ [%]")
    plt.ylabel("Tyre force [N]")
    plt.title("Tyre Forces vs Longitudinal Slip (Pacejka Magic Formula 1987)")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

def main():
    """Run the tyre force calculation and save the resulting plot."""
    args = parse_command_line_arguments()  #Parse CLI input arguments
    mu_lat, mu_long = get_friction_coefficients(args)  #Extract friction parameters

    normal_force_per_wheel = args.mass * constants.g / DEFAULT_WHEEL_COUNT  #Calculate vertical load per tyre

    kappas, lateral_forces, longitudinal_forces = compute_force_curves(fz_per_wheel=normal_force_per_wheel, #Generate force curves
        alpha=args.slip_angle,
        mu_lat=mu_lat,
        mu_long=mu_long,
    )

    results_dir = ensure_results_directory()  #Create/verify output directory
    plot_filename = build_plot_filename(args.mass, args.mu, args.slip_angle)  #Generate filename with parameters
    plot_path = os.path.join(results_dir, plot_filename)  #Full path to output file

    plot_force_curves(kappas, lateral_forces, longitudinal_forces, args.slip_angle)  #Render plot
    plt.savefig(plot_path, dpi=300, bbox_inches="tight")  #Save plot to disk
    plt.show()  #Display plot in window

    print("======================================")
    print("Tyre force calculation completed")  #Completion message
    print(f"Mass: {args.mass} kg")  #Output vehicle mass
    print(f"Slip angle input: {args.slip_angle}°")  #Output slip angle
    print(f"Normal force per wheel: {normal_force_per_wheel:.2f} N")  #Output vertical load
    print(f"Friction coefficients: mu_lat = {mu_lat}, mu_long = {mu_long}")  #Output friction values
    print(f"Plot saved to: {plot_path}")  #Output file location
    print("======================================")

if __name__ == "__main__":
    main()
