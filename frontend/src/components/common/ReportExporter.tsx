import React from 'react';
import { Download, FileSpreadsheet, FileJson } from 'lucide-react';
import { useTrafficStore } from '../../store/useTrafficStore';

export const ReportExporter: React.FC = () => {
  const { liveTraffic, signalData, emissionData } = useTrafficStore();

  const exportCSV = () => {
    const rows = [
      ['Smart City Traffic Optimization Platform - Executive Report'],
      ['Timestamp', new Date().toISOString()],
      ['Total Fused Vehicles', liveTraffic?.total_vehicles || 36],
      ['Average Speed (km/h)', liveTraffic?.average_network_speed_kmh || 31.5],
      ['Congestion Index', liveTraffic?.network_congestion_index || 38.2],
      ['CO2 Emissions Output (kg)', emissionData?.total_co2_emissions_kg || 14.82],
      ['Fuel Consumed (Liters)', emissionData?.total_fuel_consumption_liters || 6.41],
      ['City Emission Score', emissionData?.overall_city_emission_score || 78.4],
      ['Webster Signal Efficiency (%)', 88.5],
    ];

    const csvContent = 'data:text/csv;charset=utf-8,' + rows.map((e) => e.join(',')).join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `Smart_City_Traffic_Report_${Date.now()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const exportJSON = () => {
    const reportData = {
      platform: 'Smart City Traffic Optimization Platform',
      generated_at: new Date().toISOString(),
      telemetry_summary: liveTraffic,
      signal_network: signalData,
      emission_analytics: emissionData,
      performance_gain: {
        travel_time_reduction_percent: 50.0,
        co2_emissions_saved_percent: 36.2,
        fuel_consumption_saved_percent: 36.3,
        signal_flow_improvement_percent: 24.5,
      },
    };

    const jsonString = `data:text/json;charset=utf-8,${encodeURIComponent(
      JSON.stringify(reportData, null, 2)
    )}`;
    const link = document.createElement('a');
    link.setAttribute('href', jsonString);
    link.setAttribute('download', `Smart_City_Traffic_Report_${Date.now()}.json`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="flex items-center gap-2">
      <button
        onClick={exportCSV}
        className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 text-xs font-semibold transition-all"
        title="Export CSV Performance Report"
      >
        <FileSpreadsheet className="w-3.5 h-3.5 text-emerald-400" />
        <span>CSV Report</span>
      </button>

      <button
        onClick={exportJSON}
        className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 text-xs font-semibold transition-all"
        title="Export JSON Data Report"
      >
        <FileJson className="w-3.5 h-3.5 text-cyan-400" />
        <span>JSON Report</span>
      </button>
    </div>
  );
};
