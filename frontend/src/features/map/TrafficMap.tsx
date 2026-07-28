import React from 'react';
import { MapContainer, Polyline, Popup, TileLayer, Marker } from 'react-leaflet';
import L from 'leaflet';
import { FusedVehicleTelemetry, IntersectionSignalStatus } from '../../types';
import { useTrafficStore } from '../../store/useTrafficStore';

// Custom Leaflet SVG Markers
const createVehicleIcon = (vehicleClass: string, isEmergency: boolean) => {
  let color = '#0284c7'; // default cyan
  let iconSvg = '🚗';

  if (isEmergency) {
    color = '#ef4444';
    iconSvg = '🚑';
  } else if (vehicleClass === 'EV') {
    color = '#10b981';
    iconSvg = '⚡';
  } else if (vehicleClass === 'Bus') {
    color = '#6366f1';
    iconSvg = '🚌';
  } else if (vehicleClass === 'Truck') {
    color = '#f59e0b';
    iconSvg = '🚛';
  } else if (vehicleClass === 'Motorcycle') {
    color = '#a855f7';
    iconSvg = '🏍️';
  }

  const animateClass = isEmergency ? 'animate-emergency' : '';

  const html = `
    <div class="relative flex items-center justify-center w-8 h-8 rounded-full border-2 border-white shadow-xl ${animateClass}" style="background-color: ${color};">
      <span class="text-sm select-none">${iconSvg}</span>
    </div>
  `;

  return L.divIcon({
    html,
    className: 'custom-vehicle-marker',
    iconSize: [32, 32],
    iconAnchor: [16, 16],
  });
};

const createJunctionIcon = (pattern: string, isPriority: boolean) => {
  let lightColor = '#10b981'; // Green
  if (isPriority) {
    lightColor = '#ef4444'; // Red/Priority
  } else if (pattern.startsWith('yy')) {
    lightColor = '#f59e0b'; // Yellow
  }

  const html = `
    <div class="flex items-center justify-center w-7 h-7 rounded-lg border border-slate-700 bg-slate-900 shadow-xl">
      <span class="w-3.5 h-3.5 rounded-full shadow-lg ${isPriority ? 'animate-ping' : ''}" style="background-color: ${lightColor};"></span>
    </div>
  `;

  return L.divIcon({
    html,
    className: 'custom-junction-marker',
    iconSize: [28, 28],
    iconAnchor: [14, 14],
  });
};
const getRoadColor = (
  congestion: "LOW" | "MEDIUM" | "HIGH" | "SEVERE" | undefined
) => {
  switch (congestion) {
    case "LOW":
      return "#22c55e";
    case "MEDIUM":
      return "#facc15";
    case "HIGH":
      return "#f97316";
    case "SEVERE":
      return "#ef4444";
    default:
      return "#64748b";
  }
};
export const TrafficMap: React.FC = () => {
  const { liveTraffic, signalData, emergencyData, routeData, setSelectedVehicleId } =
    useTrafficStore();

    
  const roadDensityMap = new Map(
  (liveTraffic?.road_densities ?? []).map((road) => [
    road.edge_id,
    road.congestion_level,
  ])
);


  console.log("Road Densities:", liveTraffic?.road_densities);

  // Ahmedabad City Center
const center: [number, number] = [23.0225, 72.5714];

// Ahmedabad Junction Coordinates
const nodeCoords: Record<string, [number, number]> = {
  // Nehru Bridge
  INT_01: [23.0225, 72.5714],

  // Iskcon Cross Road
  INT_02: [23.0276, 72.5063],

  // Shivranjani Cross Road
  INT_03: [23.0308, 72.5305],

  // SG Highway (Pakwan Cross Road Area)
  INT_04: [23.0488, 72.5150],

  // Kalupur Railway Station
  INT_05: [23.0289, 72.6014],

  // Sardar Patel Stadium (Navrangpura)
  INT_06: [23.0380, 72.5665],
};
const junctionNames: Record<string, string> = {
  INT_01: "Nehru Bridge",
  INT_02: "Iskcon Cross Road",
  INT_03: "Shivranjani Cross Road",
  INT_04: "SG Highway",
  INT_05: "Kalupur Railway Station",
  INT_06: "Sardar Patel Stadium",
};
  // Road edges polyline definitions
  const edges = [
  {
    id: "EDGE_W01",
    from: "INT_01",
    to: "INT_06",
  },
  {
    id: "MAIN_ST_MID",
    from: "INT_06",
    to: "INT_02",
  },
  {
    id: "EDGE_S02",
    from: "INT_02",
    to: "INT_04",
  },
  {
    id: "EDGE_E02",
    from: "INT_02",
    to: "INT_03",
  },
  {
    id: "EDGE_W04",
    from: "INT_03",
    to: "INT_01",
  },
  {
    id: "EDGE_N03",
    from: "INT_05",
    to: "INT_01",
  },
  {
    id: "EDGE_N01",
    from: "INT_05",
    to: "INT_06",
  },
  {
    id: "BROADWAY_MID",
    from: "INT_06",
    to: "INT_04",
  },
];
  

  // Active Emergency Green Wave Corridor route highlight
  const activeEmergencyCorridor = emergencyData?.corridors[0];
  const emergencyPathNodes = activeEmergencyCorridor?.fastest_path_nodes || [];

  return (
    <div className="w-full h-full relative rounded-2xl overflow-hidden border border-slate-800 shadow-2xl">
      <MapContainer
        center={center}
        zoom={14}
        className="w-full h-full"
        zoomControl={false}
      >
        <TileLayer
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution="&copy; OpenStreetMap contributors"
        />

        {/* Render Road Network Polylines */}
        {edges.map((edge) => {
          const fromPos = nodeCoords[edge.from];
          const toPos = nodeCoords[edge.to];
          if (!fromPos || !toPos) return null;

          return (
            <Polyline
              key={edge.id}
              positions={[fromPos, toPos]}
              pathOptions={{
                color: getRoadColor(roadDensityMap.get(edge.id)),
                weight: 6,
                opacity: 0.9,
          }}
            />
          );
        })}

        {/* Emergency Green Wave Route Overlay (Cyan Line) */}
        {emergencyPathNodes.length >= 2 && (
          <Polyline
            positions={emergencyPathNodes
              .map((n) => nodeCoords[n])
              .filter((pos): pos is [number, number] => pos !== undefined)}
            pathOptions={{
              color: '#06b6d4',
              weight: 8,
              opacity: 0.9,
              dashArray: '10, 10',
            }}
          />
        )}

        {/* Render Junction Signals */}
        {signalData?.intersections.map((inter) => {
          const pos = nodeCoords[inter.intersection_id];
          if (!pos) return null;

          return (
            <Marker
              key={inter.intersection_id}
              position={pos}
              icon={createJunctionIcon(
                inter.signal_state_pattern,
                inter.priority_override_active
              )}
            >
              <Popup>
                <div className="p-1">
                  <h4 className="font-bold text-white text-sm">
                      {junctionNames[inter.intersection_id] ?? inter.intersection_name}
                  </h4>
                  <p className="text-xs text-cyan-400 font-semibold mt-1">
                    Phase: {inter.current_phase}
                  </p>
                  <div className="mt-2 text-xs space-y-1 text-slate-300">
                    <div>Green Duration: <span className="text-emerald-400 font-bold">{inter.green_duration_seconds}s</span></div>
                    <div>Queue Length: <span className="text-amber-400 font-bold">{inter.total_intersection_queue} vehicles</span></div>
                    <div>Avg Delay: <span className="text-white font-bold">{inter.average_intersection_delay_seconds}s</span></div>
                  </div>
                </div>
              </Popup>
            </Marker>
          );
        })}

        {/* Render Fused Vehicles */}
        {liveTraffic?.vehicles.map((veh) => {
          const lat = veh.position.latitude;
          const lng = veh.position.longitude;

          return (
            <Marker
              key={veh.vehicle_id}
              position={[lat, lng]}
              icon={createVehicleIcon(veh.vehicle_class, veh.is_emergency)}
              eventHandlers={{
                click: () => setSelectedVehicleId(veh.vehicle_id),
              }}
            >
              <Popup>
                <div className="p-1 min-w-[180px]">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-white text-sm">
                      {veh.vehicle_id}
                    </span>
                    <span
                      className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                        veh.is_emergency
                          ? 'bg-red-500/20 text-red-400 border border-red-500/40'
                          : 'bg-cyan-500/20 text-cyan-400'
                      }`}
                    >
                      {veh.vehicle_class}
                    </span>
                  </div>
                  <div className="mt-2 text-xs space-y-1 text-slate-300">
                    <div>Speed: <span className="text-white font-bold">{veh.speed_kmh} km/h</span></div>
                    <div>Road Segment: <span className="text-slate-400 font-mono">{veh.road_edge_id}</span></div>
                    <div>Sensor Confidence: <span className="text-emerald-400 font-bold">{(veh.confidence * 100).toFixed(0)}%</span></div>
                  </div>
                </div>
              </Popup>
            </Marker>
          );
        })}
      </MapContainer>
    </div>
  );
};
