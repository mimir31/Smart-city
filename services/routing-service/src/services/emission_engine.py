import logging
import random
from typing import List, Optional

from src.algorithms.eco_evaluator import EcoEvaluator
from src.domain.schemas import (
    NetworkEmissionResponse,
    RoadEmissionMetrics,
    VehicleClassEnum,
    VehicleEmissionResponse,
)
from src.graph.network_graph import RoadNetworkGraph, road_graph

logger = logging.getLogger("routing_service.emission_engine")


class EmissionEngine:
    """
    Traffic Engineering Emission Engine providing city-wide network emission analysis
    and vehicle footprint assessments.
    """

    def __init__(self, network: RoadNetworkGraph = road_graph) -> None:
        self.network = network

    def calculate_network_emissions(self) -> NetworkEmissionResponse:
        """
        Calculates city-wide network emissions breakdown across all monitored road segments.
        Exposes GET /emission/network data.
        """
        if self.network.graph.number_of_nodes() == 0:
            self.network.build_sample_city_graph()

        road_emissions: List[RoadEmissionMetrics] = []
        total_co2_g = 0.0
        total_fuel_l = 0.0
        total_nox_g = 0.0
        total_vehicles = 0

        for u, v, data in self.network.graph.edges(data=True):
            edge_id = data["edge_id"]
            length_km = data["length_km"]
            speed_kmh = data["average_speed_kmh"]
            density = data["vehicle_density"]

            # Edge level aggregated emissions for all vehicles on edge
            fuel_l, co2_g, nox_g, em_score = EcoEvaluator.calculate_full_emission_profile(
                VehicleClassEnum.CAR, length_km, speed_kmh, density
            )

            # Multiply by density (number of vehicles on edge)
            edge_co2_kg = (co2_g * density) / 1000.0
            edge_fuel_l = fuel_l * density
            edge_nox_g = nox_g * density

            total_co2_g += co2_g * density
            total_fuel_l += edge_fuel_l
            total_nox_g += edge_nox_g
            total_vehicles += density

            if em_score >= 80.0:
                pollution_cat = "GREEN_ZONE"
            elif em_score >= 55.0:
                pollution_cat = "MODERATE"
            else:
                pollution_cat = "POLLUTION_HOTSPOT"

            road_emissions.append(
                RoadEmissionMetrics(
                    edge_id=edge_id,
                    from_node=u,
                    to_node=v,
                    length_km=round(length_km, 2),
                    vehicle_count=density,
                    average_speed_kmh=round(speed_kmh, 1),
                    total_co2_kg=round(edge_co2_kg, 2),
                    total_fuel_liters=round(edge_fuel_l, 2),
                    total_nox_grams=round(edge_nox_g, 2),
                    average_emission_score=round(em_score, 1),
                    pollution_category=pollution_cat,
                )
            )

        # Sort corridors by highest CO2 pollution to identify hotspots
        top_polluters = sorted(road_emissions, key=lambda x: x.total_co2_kg, reverse=True)[:3]

        total_co2_kg = round(total_co2_g / 1000.0, 2)
        overall_score = max(
            10.0,
            min(
                100.0,
                round(
                    sum(r.average_emission_score for r in road_emissions) / len(road_emissions),
                    1,
                )
                if road_emissions
                else 85.0,
            ),
        )

        return NetworkEmissionResponse(
            monitored_edges_count=len(road_emissions),
            total_network_vehicles=total_vehicles,
            total_co2_emissions_kg=total_co2_kg,
            total_fuel_consumption_liters=round(total_fuel_l, 2),
            total_nox_emissions_grams=round(total_nox_g, 2),
            overall_city_emission_score=overall_score,
            top_polluting_corridors=top_polluters,
            road_emissions=road_emissions,
        )

    def calculate_vehicle_emission(
        self,
        vehicle_id: str,
        vehicle_class: VehicleClassEnum = VehicleClassEnum.CAR,
        speed_kmh: float = 45.0,
        distance_km: float = 5.0,
        density: int = 6,
    ) -> VehicleEmissionResponse:
        """
        Calculates environmental emission footprint for an individual vehicle.
        Exposes GET /emission/vehicle/{id} data.
        """
        # Parse potential vehicle class encoded in vehicle_id
        v_id_lower = vehicle_id.lower()
        if "bus" in v_id_lower:
            vehicle_class = VehicleClassEnum.BUS
        elif "truck" in v_id_lower:
            vehicle_class = VehicleClassEnum.TRUCK
        elif "moto" in v_id_lower:
            vehicle_class = VehicleClassEnum.MOTORCYCLE
        elif "ev" in v_id_lower:
            vehicle_class = VehicleClassEnum.EV
        elif "emerg" in v_id_lower or "amb" in v_id_lower:
            vehicle_class = VehicleClassEnum.EMERGENCY_VEHICLE

        fuel_l, co2_g, nox_g, em_score = EcoEvaluator.calculate_full_emission_profile(
            vehicle_class=vehicle_class,
            distance_km=distance_km,
            speed_kmh=speed_kmh,
            traffic_density=density,
        )

        if em_score >= 90.0:
            impact_level = "ULTRA_LOW"
        elif em_score >= 75.0:
            impact_level = "LOW"
        elif em_score >= 55.0:
            impact_level = "MODERATE"
        elif em_score >= 35.0:
            impact_level = "HIGH"
        else:
            impact_level = "SEVERE"

        return VehicleEmissionResponse(
            vehicle_id=vehicle_id,
            vehicle_class=vehicle_class,
            average_speed_kmh=round(speed_kmh, 1),
            distance_km=round(distance_km, 2),
            traffic_density=density,
            co2_emissions_grams=round(co2_g, 2),
            co2_emissions_kg=round(co2_g / 1000.0, 3),
            fuel_consumption_liters=round(fuel_l, 4),
            nox_emissions_grams=round(nox_g, 3),
            emission_score=em_score,
            environmental_impact_level=impact_level,
        )


# Global singleton emission engine instance
emission_engine = EmissionEngine()
