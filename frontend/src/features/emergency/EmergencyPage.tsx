import React, { useState } from 'react';
import { AlertTriangle, ShieldAlert, CheckCircle2, Clock, MapPin, StopCircle } from 'lucide-react';
import { useTrafficStore } from '../../store/useTrafficStore';
import { endEmergencyCorridor, startEmergencyCorridor } from '../../services/api';

export const EmergencyPage: React.FC = () => {
  const { emergencyData, refreshAllData } = useTrafficStore();

  const [vehicleId, setVehicleId] = useState('AMBULANCE_911');
  const [source, setSource] = useState('INT_01');
  const [destination, setDestination] = useState('INT_04');
  const [triggering, setTriggering] = useState(false);

  const activeCorridors = emergencyData?.corridors || [];

  const handleStartCorridor = async (e: React.FormEvent) => {
    e.preventDefault();
    setTriggering(true);
    await startEmergencyCorridor(vehicleId, source, destination);
    await refreshAllData();
    setTriggering(false);
  };

  const handleEndCorridor = async (corridorId: string) => {
    await endEmergencyCorridor(corridorId);
    await refreshAllData();
  };

  return (
    <div className="h-[calc(100vh-4rem)] p-6 space-y-6 overflow-y-auto">
      {/* Top Banner */}
      <div className="glass-panel p-6 rounded-2xl border border-red-500/30 bg-red-950/10 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="p-3 rounded-xl bg-red-500/20 text-red-400 border border-red-500/40 animate-pulse">
            <ShieldAlert className="w-6 h-6" />
          </div>
          <div>
            <h3 className="font-bold text-white text-base">Emergency Green Wave Corridor Center</h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Automatically calculates fastest hospital corridor, locks traffic signals green ahead of emergency vehicles, and predicts junction ETAs.
            </p>
          </div>
        </div>

        <div className="text-right">
          <div className="text-xs text-slate-400">Active Green Waves</div>
          <div className="text-2xl font-black text-red-400 mt-0.5">
            {activeCorridors.length} Corridor Active
          </div>
        </div>
      </div>

      {/* Trigger Form & Active Corridors Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Trigger Emergency Corridor Form */}
        <div className="glass-panel p-6 rounded-2xl border border-slate-800 h-fit">
          <h4 className="font-bold text-white text-sm mb-4 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-red-400" />
            Dispatch Emergency Vehicle Green Wave
          </h4>

          <form onSubmit={handleStartCorridor} className="space-y-4 text-xs">
            <div>
              <label className="block font-semibold text-slate-400 mb-1">
                Emergency Vehicle ID
              </label>
              <input
                type="text"
                value={vehicleId}
                onChange={(e) => setVehicleId(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 text-white rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-red-500"
              />
            </div>

            <div>
              <label className="block font-semibold text-slate-400 mb-1">
                Origin Junction
              </label>
              <select
  value={source}
  onChange={(e) => setSource(e.target.value)}
  className="w-full bg-slate-900 border border-slate-700 text-white rounded-xl px-3 py-2"
>
  <option value="INT_01">
    INT_01 (Nehru Bridge)
  </option>

  <option value="INT_02">
    INT_02 (Iskcon Cross Road)
  </option>

  <option value="INT_03">
    INT_03 (Shivranjani Cross Road)
  </option>

  <option value="INT_04">
    INT_04 (SG Highway)
  </option>

  <option value="INT_05">
    INT_05 (Kalupur Railway Station)
  </option>

  <option value="INT_06">
    INT_06 (Sardar Patel Stadium)
  </option>
</select>
            </div>

            <div>
              <label className="block font-semibold text-slate-400 mb-1">
                Destination Hospital Node
              </label>
              <select
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 text-white rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-red-500"
              >
                <option value="INT_04">
 INT_04 (Civil Hospital Ahmedabad)
</option>
              </select>
            </div>

            <button
              type="submit"
              disabled={triggering}
              className="w-full bg-gradient-to-r from-red-600 to-rose-600 hover:from-red-500 hover:to-rose-500 text-white font-bold py-3 px-4 rounded-xl shadow-lg shadow-red-500/20 transition-all text-xs flex items-center justify-center gap-2"
            >
              <ShieldAlert className="w-4 h-4" />
              <span>{triggering ? 'Locking Signal Corridors...' : 'Trigger Green Wave Corridor'}</span>
            </button>
          </form>
        </div>

        {/* Active Corridors List */}
        <div className="lg:col-span-2 space-y-4">
          <h4 className="font-bold text-slate-400 uppercase text-xs tracking-wider">
            Active Emergency Corridors & Rolling Green Waves ({activeCorridors.length})
          </h4>

          {activeCorridors.map((c) => (
            <div
              key={c.corridor_id}
              className="glass-panel p-6 rounded-2xl border border-red-500/40 bg-slate-900/90 space-y-4 shadow-2xl"
            >
              <div className="flex items-center justify-between pb-3 border-b border-slate-800">
                <div className="flex items-center gap-3">
                  <span className="font-bold text-white text-base">{c.vehicle_id}</span>
                  <span className="text-xs px-2.5 py-0.5 rounded-full bg-red-500/20 text-red-400 border border-red-500/40 font-bold animate-pulse">
                    {c.vehicle_type} Priority Active
                  </span>
                </div>
                <button
                  onClick={() => handleEndCorridor(c.corridor_id)}
                  className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 text-xs font-semibold"
                >
                  <StopCircle className="w-4 h-4 text-red-400" />
                  <span>Release Corridor</span>
                </button>
              </div>

              {/* Corridor Summary Stats */}
              <div className="grid grid-cols-3 gap-3 text-xs">
                <div className="bg-slate-950 p-3 rounded-xl border border-slate-800">
                  <div className="text-slate-400 flex items-center gap-1">
                    <Clock className="w-3.5 h-3.5 text-cyan-400" />
                    Total Corridor ETA
                  </div>
                  <div className="text-lg font-black text-cyan-400 mt-1">
                    {c.total_eta_minutes} mins ({c.total_eta_seconds}s)
                  </div>
                </div>

                <div className="bg-slate-950 p-3 rounded-xl border border-slate-800">
                  <div className="text-slate-400 flex items-center gap-1">
                    <MapPin className="w-3.5 h-3.5 text-emerald-400" />
                    Corridor Distance
                  </div>
                  <div className="text-lg font-black text-emerald-400 mt-1">
                    {c.total_distance_km} km
                  </div>
                </div>

                <div className="bg-slate-950 p-3 rounded-xl border border-slate-800">
                  <div className="text-slate-400">Emergency Speed</div>
                  <div className="text-lg font-black text-white mt-1">
                    {c.current_vehicle_speed_kmh} km/h
                  </div>
                </div>
              </div>

              {/* Rolling Green Wave Junction Progress Timeline */}
              <div className="pt-2">
                <div className="text-xs font-semibold text-slate-400 mb-3">
                  Synchronized Green Wave Junction Status
                </div>
                <div className="space-y-2">
                  {c.green_wave_junctions.map((j) => (
                    <div
                      key={j.intersection_id}
                      className="p-3 rounded-xl bg-slate-950/70 border border-slate-800 flex items-center justify-between text-xs"
                    >
                      <div className="flex items-center gap-3">
                        <span className="w-6 h-6 rounded-full bg-cyan-500/20 text-cyan-400 flex items-center justify-center font-bold text-xs">
                          {j.sequence_order}
                        </span>
                        <div>
                          <div className="font-bold text-white">{j.name}</div>
                          <div className="text-[11px] text-slate-400">
                            Distance: {j.distance_from_vehicle_km} km
                          </div>
                        </div>
                      </div>

                      <div className="text-right">
                        <span className="flex items-center gap-1 text-emerald-400 font-bold">
                          <CheckCircle2 className="w-3.5 h-3.5" />
                          LOCKED GREEN (ETA {j.predicted_arrival_seconds}s)
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
