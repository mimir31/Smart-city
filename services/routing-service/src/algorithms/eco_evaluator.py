import math
from typing import Tuple
from src.domain.schemas import VehicleClassEnum


class EcoEvaluator:
    """
    Traffic Engineering Emission Engine using COPERT IV / HFA urban approximations.
    Calculates CO2, Fuel Consumption, NOx, and Emission Score per road/vehicle.
    """

    @staticmethod
    def calculate_full_emission_profile(
        vehicle_class: VehicleClassEnum,
        distance_km: float,
        speed_kmh: float,
        traffic_density: int,
    ) -> Tuple[float, float, float, float]:
        """
        Calculates full emission metrics for a vehicle or road segment.
        Returns:
            (fuel_consumption_liters, co2_emissions_grams, nox_emissions_grams, emission_score)
        """
        distance_km = max(0.01, distance_km)
        speed_kmh = max(5.0, speed_kmh)

        # 1. Base Fuel Consumption Rates (Liters per 100km at 60 km/h)
        base_liters_per_km = {
            VehicleClassEnum.CAR: 0.070,
            VehicleClassEnum.MOTORCYCLE: 0.035,
            VehicleClassEnum.BUS: 0.280,
            VehicleClassEnum.TRUCK: 0.350,
            VehicleClassEnum.EMERGENCY_VEHICLE: 0.120,
            VehicleClassEnum.EV: 0.0,  # Zero direct tailpipe fuel
        }.get(vehicle_class, 0.070)

        # Base NOx Emission Factors (Grams per km at 60 km/h)
        base_nox_per_km = {
            VehicleClassEnum.CAR: 0.35,        # EURO 5/6 gasoline/diesel blend
            VehicleClassEnum.MOTORCYCLE: 0.15,
            VehicleClassEnum.BUS: 2.80,        # Heavy duty diesel bus
            VehicleClassEnum.TRUCK: 3.20,      # Heavy freight diesel truck
            VehicleClassEnum.EMERGENCY_VEHICLE: 0.85,
            VehicleClassEnum.EV: 0.0,          # Zero direct tailpipe NOx
        }.get(vehicle_class, 0.35)

        # Speed Penalty Multipliers
        # Fuel consumption penalty curve: parabolic minimum at 60 km/h
        speed_fuel_mult = 1.0 + 0.0004 * ((speed_kmh - 60.0) ** 2)

        # NOx penalty curve: low speeds (stop-and-go idling) produce incomplete combustion & cold SCR catalysts
        speed_nox_mult = max(0.7, 1.8 - 0.015 * speed_kmh)

        # Density Penalty Multipliers (Congestion)
        density_penalty = 1.0 + max(0.0, (traffic_density - 4) * 0.06)

        # Handle Electric Vehicles (EV)
        if vehicle_class == VehicleClassEnum.EV:
            # Energy consumption ~0.18 kWh/km
            energy_kwh = distance_km * 0.18 * speed_fuel_mult * density_penalty
            # Indirect power grid CO2 ~40 g CO2/kWh, 0 direct NOx
            co2_grams = energy_kwh * 40.0
            nox_grams = 0.0
            fuel_liters = 0.0
            emission_score = 98.5
            return 0.0, round(co2_grams, 2), 0.0, emission_score

        # 2. Total Fuel Consumption (Liters)
        fuel_liters = distance_km * base_liters_per_km * speed_fuel_mult * density_penalty

        # 3. Total CO2 Emissions (Grams)
        # Tailpipe factor: ~2310 grams CO2 per Liter of fuel
        co2_grams = fuel_liters * 2310.0

        # 4. Total NOx Emissions (Grams)
        nox_grams = distance_km * base_nox_per_km * speed_nox_mult * density_penalty

        # 5. Emission Score (0.0 to 100.0)
        # Scaled green score: 100 - (CO2 penalty + NOx penalty + density penalty)
        co2_per_km_g = co2_grams / distance_km
        nox_per_km_g = nox_grams / distance_km

        penalty = (co2_per_km_g * 0.12) + (nox_per_km_g * 6.5) + (max(0, traffic_density - 4) * 2.0)
        emission_score = max(5.0, min(100.0, round(100.0 - penalty, 1)))

        return (
            round(fuel_liters, 4),
            round(co2_grams, 2),
            round(nox_grams, 3),
            emission_score,
        )

    @staticmethod
    def calculate_fuel_and_co2(
        vehicle_class: VehicleClassEnum,
        distance_km: float,
        speed_kmh: float,
        vehicle_density: int,
    ) -> Tuple[float, float]:
        """
        Backward compatibility wrapper returning (fuel_consumption_liters, co2_emissions_grams).
        """
        fuel, co2, _, _ = EcoEvaluator.calculate_full_emission_profile(
            vehicle_class, distance_km, speed_kmh, vehicle_density
        )
        return fuel, co2
