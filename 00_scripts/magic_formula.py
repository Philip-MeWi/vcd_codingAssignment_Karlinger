"""Tyre force calculator using the Pacejka Magic Formula.

This module loads tyre coefficients from `data/tyre_model.json` and computes
lateral and longitudinal tyre forces for a given normal load, slip angle,
and longitudinal slip.

References:
- Bakker, E., Nyborg, L., & Pacejka, H. B. (1987).
  Tyre Modelling for Use in Vehicle Dynamics Studies. SAE Transactions.
"""

import json
import os
import numpy as np

class MagicFormula:
    """Pacejka tyre model for lateral and longitudinal force generation.

    Attributes:
        Fz (float): Vertical normal force on the tyre [N].
        alpha (float): Slip angle [deg].
        kappa (float): Longitudinal slip [%].
        mu_lat (float): Lateral friction coefficient.
        mu_long (float): Longitudinal friction coefficient.
    """

    def __init__(self, Fz=2500.0, alpha=0.0, kappa=0.0, mu_lat=1.0, mu_long=1.0):
        """Initialize the tyre model with default parameter values."""
        self.Fz = Fz
        self.alpha = alpha
        self.kappa = kappa
        self.mu_lat = mu_lat
        self.mu_long = mu_long

        self.data = self.load_tyre_data()  # Load tyre model coefficients from data file
        self._pacejka_params_cache = {}  # Cache computed Pacejka parameters for performance

    def load_tyre_data(self):
        """Load tyre coefficient data from the project JSON file."""
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  #Get project root from script location
        file_path = os.path.join(project_root, "data", "tyre_model.json")  #Construct path to tyre model file
        
        with open(file_path, "r", encoding="utf-8") as json_file:  #Open and read JSON file
            tyre_definition = json.load(json_file)  #Parse JSON content

        return tyre_definition["tyre_model"]  #Return tyre model coefficients

    def get_coefficients(self, mode):
        """Return merged Pacejka coefficients for the requested mode."""
        table2 = self.data["table_2"][mode]["coefficients"]  # Base coefficients from table 2
        table3 = self.data["table_3"].get(mode, {}).get("coefficients", {})  # Override coefficients from table 3
        return {**table2, **table3}  # Merge table 2 and table 3 coefficients

    def _get_load_dependent_parameters(self, mode):
        """Interpolate load-dependent Pacejka parameters from table 1."""
        if "table_1" not in self.data or mode not in self.data["table_1"]:  # Check if table 1 data exists
            return None

        loads = self.data["table_1"][mode]["loads"]  # Retrieve load-dependent parameters
        fz_kn = self.Fz / 1000.0  # Convert normal force from N to kN
        available_loads = sorted(float(value) for value in loads)  # Sort available load values

        if fz_kn <= available_loads[0]:  # Clamp to minimum load
            selected_loads = (available_loads[0], available_loads[0])
        elif fz_kn >= available_loads[-1]:  # Clamp to maximum load
            selected_loads = (available_loads[-1], available_loads[-1])
        else:  # Find bracketing loads for interpolation
            lower_load = available_loads[0]
            upper_load = available_loads[-1]
            for index in range(len(available_loads) - 1):
                if available_loads[index] <= fz_kn <= available_loads[index + 1]:  # Find load bracket
                    lower_load = available_loads[index]
                    upper_load = available_loads[index + 1]
                    break
            selected_loads = (lower_load, upper_load)

        lower_params = loads[str(int(selected_loads[0]))]  # Get parameters at lower load
        upper_params = loads[str(int(selected_loads[1]))]  # Get parameters at upper load

        if selected_loads[0] == selected_loads[1]:  # No interpolation needed
            return {key: float(value) for key, value in lower_params.items()}

        ratio = (fz_kn - selected_loads[0]) / (
            selected_loads[1] - selected_loads[0]
        )  # Calculate interpolation factor [0, 1]
        return {
            key: float(lower_params[key]) * (1.0 - ratio)
            + float(upper_params[key]) * ratio
            for key in lower_params
        }

    def _compute_d_term(self, fz_kn, coeffs):
        """Compute the D parameter in the Pacejka formula."""
        return coeffs["a1"] * fz_kn**2 + coeffs["a2"] * fz_kn

    def _compute_e_term(self, fz_kn, coeffs):
        """Compute the E parameter in the Pacejka formula."""
        return coeffs["a6"] * fz_kn**2 + coeffs["a7"] * fz_kn + coeffs["a8"]

    def _compute_b_fx(self, fz_kn, c_fx, d_term, coeffs):
        """Compute the longitudinal stiffness factor B for Fx."""
        bcd = (
            coeffs["a3"] * fz_kn**2 + coeffs["a4"] * fz_kn
        ) / np.exp(coeffs["a5"] * fz_kn)
        return bcd / (c_fx * d_term + 1e-12)

    def _compute_b_fy(self, fz_kn, c_fy, d_term, coeffs):
        """Compute the lateral stiffness factor B for Fy."""
        a12 = 1.0
        gamma = 0.0
        bcd = (
            coeffs["a3"]
            * np.sin(coeffs["a4"] * np.arctan(coeffs["a5"] * fz_kn))
            * (1.0 - a12 * abs(gamma))
        )
        return bcd / (c_fy * d_term + 1e-12)

    def _compute_phi_fx(self, kappa, b_term, e_term):
        """Compute the longitudinal internal angle Phi for Fx."""
        if abs(b_term) < 1e-12:
            return (1.0 - e_term) * kappa

        return (1.0 - e_term) * kappa + (e_term / b_term) * np.arctan(
            b_term * kappa
        )

    def _compute_phi_fy(self, alpha, b_term, e_term):
        """Compute the lateral internal angle Phi for Fy."""
        if abs(b_term) < 1e-12:
            return (1.0 - e_term) * alpha

        return (1.0 - e_term) * alpha + (e_term / b_term) * np.arctan(
            b_term * alpha
        )

    def _compute_pacejka_parameters(self, mode):
        """Return Pacejka parameters for the requested force mode."""
        if mode in self._pacejka_params_cache:  # Return cached parameters if available
            return self._pacejka_params_cache[mode]

        fz_kn = self.Fz / 1000.0  # Convert to kN
        load_params = self._get_load_dependent_parameters(mode)  # Try to get pre-computed load-dependent params
        if load_params is not None:  # If load-dependent parameters exist, use them
            params = {
                "D": load_params["D"],
                "C": load_params["C"],
                "B": load_params["B"],
                "E": load_params["E"],
                "Sh": load_params.get("Sh", 0.0),
                "Sv": load_params.get("Sv", 0.0),
            }
            self._pacejka_params_cache[mode] = params  # Cache parameters
            return params

        coeffs = self.get_coefficients(mode)  # Get mode-specific Pacejka coefficients

        d_term = self._compute_d_term(fz_kn, coeffs)  # Vertical force effect parameter
        e_term = self._compute_e_term(fz_kn, coeffs)  # Curvature parameter
        c_term = coeffs["a3"]  # Shape factor

        if mode == "Fx":  # Longitudinal force stiffness
            b_term = self._compute_b_fx(
                fz_kn=fz_kn,
                c_fx=c_term,
                d_term=d_term,
                coeffs=coeffs,
            )
        elif mode == "Fy":  # Lateral force stiffness
            b_term = self._compute_b_fy(
                fz_kn=fz_kn,
                c_fy=c_term,
                d_term=d_term,
                coeffs=coeffs,
            )
        else:
            b_term = 0.0  # Default if mode not recognized

        params = {
            "D": d_term,
            "C": c_term,
            "B": b_term,
            "E": e_term,
            "Sh": 0.0,
            "Sv": 0.0,
        }  # Store computed parameters
        self._pacejka_params_cache[mode] = params  # Cache for future use
        return params

    def lateral_force(self):
        """Calculate the lateral tyre force Fy using the full Pacejka formula."""
        params = self._compute_pacejka_parameters("Fy")  # Get Fy-specific parameters
        alpha = self.alpha + params["Sh"]  # Apply lateral shift
        phi = self._compute_phi_fy(
            alpha=alpha, b_term=params["B"], e_term=params["E"]
        )  # Compute internal slip angle

        fy = params["D"] * np.sin(
            params["C"] * np.arctan(params["B"] * phi)
        ) + params["Sv"]  # Pacejka formula with vertical shift
        return fy * self.mu_lat  # Apply friction coefficient

    def longitudinal_force(self):
        """Calculate the longitudinal tyre force Fx using the full Pacejka formula."""
        params = self._compute_pacejka_parameters("Fx")  # Get Fx-specific parameters
        kappa = self.kappa + params["Sh"]  # Apply longitudinal shift
        phi = self._compute_phi_fx(
            kappa=kappa, b_term=params["B"], e_term=params["E"]
        )  # Compute internal slip ratio

        fx = params["D"] * np.sin(
            params["C"] * np.arctan(params["B"] * phi)
        ) + params["Sv"]  # Pacejka formula with vertical shift
        return fx * self.mu_long  # Apply friction coefficient