import os
import logging

logger = logging.getLogger("simulation_service.sumo_builder")

def ensure_sumo_configuration_files(config_path: str = "src/sumo/sample_grid.sumocfg") -> str:
    """
    Ensures that a valid SUMO network configuration (.sumocfg) exists.
    Creates directory and placeholder SUMO network files if missing.
    """
    os.makedirs(os.path.dirname(config_path), exist_ok=True)

    if not os.path.exists(config_path):
        logger.info(f"Generating default SUMO configuration at '{config_path}'...")
        
        # Write basic .sumocfg file
        sumocfg_content = """<?xml version="1.0" encoding="UTF-8"?>
<configuration xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/sumoConfiguration.xsd">
    <input>
        <net-file value="net.net.xml"/>
        <route-files value="routes.rou.xml"/>
    </input>
    <time>
        <begin value="0"/>
        <end value="86400"/>
        <step-length value="1.0"/>
    </time>
    <processing>
        <time-to-teleport value="-1"/>
    </processing>
</configuration>
"""
        with open(config_path, "w", encoding="utf-8") as f:
            f.write(sumocfg_content)

    return config_path
