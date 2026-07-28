import React, { useEffect, useState } from 'react';
import {
  Activity,
  BarChart3,
  Clock,
  FileText,
  Fuel,
  Gauge,
  Leaf,
  ShieldAlert,
  Zap,
} from 'lucide-react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler,
  ArcElement,
} from 'chart.js';
import { Line, Bar, Doughnut } from 'react-chartjs-2';
import { StatCard } from '../../components/common/StatCard';
import { useTrafficStore } from '../../store/useTrafficStore';
import { fetchExplainableLogs } from '../../services/api';
import { ExplainabilityLogsResponse } from '../../types';

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler,
  ArcElement
);

type TimeGranularity = 'live' | 'hourly' | 'daily';

export const AnalyticsPage: React.FC = () => {
  const { liveTraffic, signalData, emissionData } = useTrafficStore();
  const [timeframe, setTimeframe] = useState<TimeGranularity>('hourly');
  const [logsResponse, setLogsResponse] = useState<ExplainabilityLogsResponse | null>(null);

  useEffect(() => {
    fetchExplainableLogs().then(setLogsResponse);
  }, []);

  // Operational metrics
  const avgTravelTimeMins = 2.4;
  const avgWaitingTimeSec = 12.8;
  const co2ReductionPct = 18.5;
  const fuelSavingsLiters = 14.2;
  const signalEfficiencyPct = 88.5;
  const emergencyResponseMins = 1.7;
  const vehicleThroughputHr = 1420;

  // Chart 1 Data: Travel & Waiting Time Trends
  const timeLabels = {
    live: ['10s ago', '8s ago', '6s ago', '4s ago', '2s ago', 'Now'],
    hourly: ['08:00', '10:00', '12:00', '14:00', '16:00', '18:00', '20:00'],
    daily: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
  }[timeframe];

  const travelTimeData = {
    live: [2.8, 2.6, 2.5, 2.4, 2.4, 2.3],
    hourly: [3.4, 3.1, 2.8, 2.6, 2.5, 2.4, 2.3],
    daily: [3.8, 3.5, 3.1, 2.9, 2.7, 2.4, 2.2],
  }[timeframe];

  const waitingTimeData = {
    live: [15.2, 14.5, 13.8, 13.1, 12.9, 12.8],
    hourly: [22.4, 19.1, 16.5, 14.8, 13.9, 13.2, 12.8],
    daily: [26.0, 23.4, 20.1, 17.5, 15.2, 13.5, 12.8],
  }[timeframe];

  const travelWaitChartData = {
    labels: timeLabels,
    datasets: [
      {
        label: 'Avg Travel Time (mins)',
        data: travelTimeData,
        borderColor: '#06b6d4',
        backgroundColor: 'rgba(6, 182, 212, 0.15)',
        fill: true,
        tension: 0.4,
      },
      {
        label: 'Avg Waiting Delay (sec)',
        data: waitingTimeData,
        borderColor: '#f59e0b',
        backgroundColor: 'rgba(245, 158, 11, 0.15)',
        fill: true,
        tension: 0.4,
      },
    ],
  };

  // Chart 2 Data: CO2 & Fuel Savings
  const co2SavingsData = {
    live: [0.8, 1.2, 1.5, 1.9, 2.2, 2.6],
    hourly: [1.2, 2.5, 4.8, 7.1, 9.5, 12.0, 14.8],
    daily: [12.0, 24.5, 38.0, 52.0, 68.0, 85.0, 104.2],
  }[timeframe];

  const fuelSavingsData = {
    live: [0.3, 0.5, 0.7, 0.9, 1.1, 1.3],
    hourly: [0.8, 1.8, 3.5, 5.2, 7.8, 10.4, 14.2],
    daily: [8.5, 18.2, 29.0, 41.5, 54.0, 68.2, 84.5],
  }[timeframe];

  const ecoSavingsChartData = {
    labels: timeLabels,
    datasets: [
      {
        label: 'CO2 Reduction (kg)',
        data: co2SavingsData,
        backgroundColor: '#10b981',
        borderRadius: 8,
      },
      {
        label: 'Fuel Saved (Liters)',
        data: fuelSavingsData,
        backgroundColor: '#3b82f6',
        borderRadius: 8,
      },
    ],
  };

  // Chart 3 Data: Signal Efficiency per Junction
  const signalEfficiencyChartData = {
    labels: ['INT_01 Main', 'INT_02 Main', 'INT_03 Bway', 'INT_04 Bway'],
    datasets: [
      {
        data: [88.5, 82.0, 92.4, 85.1],
        backgroundColor: ['#10b981', '#06b6d4', '#6366f1', '#f59e0b'],
        borderWidth: 0,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        labels: { color: '#94a3b8', font: { family: 'inherit', size: 12 } },
      },
      tooltip: {
        backgroundColor: '#0f172a',
        titleColor: '#f8fafc',
        bodyColor: '#cbd5e1',
        borderColor: '#334155',
        borderWidth: 1,
      },
    },
    scales: {
      x: { ticks: { color: '#64748b' }, grid: { color: 'rgba(51, 65, 85, 0.3)' } },
      y: { ticks: { color: '#64748b' }, grid: { color: 'rgba(51, 65, 85, 0.3)' } },
    },
  };

  return (
    <div className="h-[calc(100vh-4rem)] p-6 space-y-6 overflow-y-auto">
      {/* Top Header & Granularity Timeframe Selector */}
      <div className="glass-panel p-6 rounded-2xl border border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h3 className="font-bold text-white text-lg flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-cyan-400" />
            Smart City Traffic Analytics & Performance Metrics
          </h3>
          <p className="text-xs text-slate-400 mt-1">
            Real-time, hourly, and daily performance metrics across travel time, delays, emissions, signal efficiency, and throughput.
          </p>
        </div>

        {/* Granularity Tabs */}
        <div className="flex items-center gap-1 bg-slate-950 p-1.5 rounded-xl border border-slate-800 self-start md:self-auto">
          {(['live', 'hourly', 'daily'] as TimeGranularity[]).map((t) => (
            <button
              key={t}
              onClick={() => setTimeframe(t)}
              className={`px-4 py-1.5 rounded-lg text-xs font-bold capitalize transition-all ${
                timeframe === t
                  ? 'bg-gradient-to-r from-cyan-500 to-blue-600 text-white shadow-md'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              {t === 'live' ? '🔴 Live (1s)' : t === 'hourly' ? '⏱️ Hourly' : '📅 Daily'}
            </button>
          ))}
        </div>
      </div>

      {/* Required Analytics Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <StatCard
          title="Avg Travel Time"
          value={`${avgTravelTimeMins} mins`}
          subtitle="Network-wide journey duration"
          icon={Clock}
          color="cyan"
          trend="-18% vs unoptimized baseline"
        />
        <StatCard
          title="Avg Waiting Time"
          value={`${avgWaitingTimeSec}s`}
          subtitle="Intersection halted delay"
          icon={Gauge}
          color="amber"
          trend="-32% delay reduction"
        />
        <StatCard
          title="CO2 Reduction"
          value={`${co2ReductionPct}%`}
          subtitle="Saved 3.4 kg CO2 today"
          icon={Leaf}
          color="emerald"
          trend="+18.5% eco efficiency"
        />
        <StatCard
          title="Fuel Savings"
          value={`${fuelSavingsLiters} L`}
          subtitle="Total fuel saved"
          icon={Fuel}
          color="indigo"
          trend="14.2 Liters saved today"
        />
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
        <StatCard
          title="Signal Efficiency"
          value={`${signalEfficiencyPct}%`}
          subtitle="Webster Optimization Rating"
          icon={Zap}
          color="cyan"
          trend="88.5% optimal green split"
        />
        <StatCard
          title="Emergency Response Time"
          value={`${emergencyResponseMins} mins`}
          subtitle="Average Hospital ETA"
          icon={ShieldAlert}
          color="red"
          trend="Saved 2.4 mins per dispatch"
        />
        <StatCard
          title="Vehicle Throughput"
          value={`${vehicleThroughputHr} veh/hr`}
          subtitle="Corridor capacity flow"
          icon={Activity}
          color="emerald"
          trend="+24% flow capacity"
        />
      </div>

      {/* Chart.js Graphs Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Chart 1: Travel & Waiting Time Trends */}
        <div className="lg:col-span-2 glass-panel p-6 rounded-2xl border border-slate-800 h-80">
          <div className="flex items-center justify-between mb-4">
            <h4 className="font-bold text-white text-sm">
              Average Travel Time & Waiting Delay ({timeframe.toUpperCase()} Trend)
            </h4>
            <span className="text-[10px] font-bold text-cyan-400 bg-cyan-500/10 border border-cyan-500/30 px-2 py-0.5 rounded">
              Chart.js Line Graph
            </span>
          </div>
          <div className="h-60">
            <Line data={travelWaitChartData} options={chartOptions} />
          </div>
        </div>

        {/* Chart 3: Signal Efficiency Doughnut */}
        <div className="glass-panel p-6 rounded-2xl border border-slate-800 h-80">
          <div className="flex items-center justify-between mb-4">
            <h4 className="font-bold text-white text-sm">Signal Efficiency per Junction</h4>
            <span className="text-[10px] font-bold text-indigo-400 bg-indigo-500/10 border border-indigo-500/30 px-2 py-0.5 rounded">
              Webster %
            </span>
          </div>
          <div className="h-60">
            <Doughnut
              data={signalEfficiencyChartData}
              options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                  legend: { position: 'bottom', labels: { color: '#94a3b8', font: { size: 11 } } },
                },
              }}
            />
          </div>
        </div>
      </div>

      {/* Chart 2: CO2 & Fuel Savings Bar Graph */}
      <div className="glass-panel p-6 rounded-2xl border border-slate-800 h-80">
        <div className="flex items-center justify-between mb-4">
          <h4 className="font-bold text-white text-sm">
            CO2 Reduction (kg) & Fuel Consumption Savings (Liters) ({timeframe.toUpperCase()} Trend)
          </h4>
          <span className="text-[10px] font-bold text-emerald-400 bg-emerald-500/10 border border-emerald-500/30 px-2 py-0.5 rounded">
            Chart.js Bar Graph
          </span>
        </div>
        <div className="h-60">
          <Bar data={ecoSavingsChartData} options={chartOptions} />
        </div>
      </div>

      {/* Human-Readable Explainability Decision Log Feed */}
      <div className="glass-panel p-6 rounded-2xl border border-slate-800 space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-slate-800">
          <div className="flex items-center gap-2">
            <FileText className="w-5 h-5 text-cyan-400" />
            <h3 className="font-bold text-white text-base">
              Human-Readable AI Decision Log Feed (GET /logs/explain)
            </h3>
          </div>
          <span className="text-xs font-bold text-cyan-400 bg-cyan-500/10 border border-cyan-500/30 px-2.5 py-1 rounded-lg">
            {logsResponse?.total_logs_count || 0} Logs
          </span>
        </div>

        <div className="space-y-3 max-h-96 overflow-y-auto pr-1">
          {logsResponse?.logs.map((log) => (
            <div
              key={log.log_id}
              className="glass-panel-hover p-4 rounded-xl border border-slate-800/80 bg-slate-950/50 space-y-2 text-xs"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-[11px] text-slate-400">{log.log_id}</span>
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-cyan-500/20 text-cyan-400 border border-cyan-500/30">
                    {log.category}
                  </span>
                  <span className="font-bold text-white text-xs">{log.chosen_action}</span>
                </div>
                <span className="text-[10px] text-slate-400">
                  {new Date(log.timestamp).toLocaleTimeString()}
                </span>
              </div>

              {/* Human-Readable Explanation */}
              <div className="p-3 rounded-lg bg-slate-900 border border-slate-800/80 text-white font-medium leading-relaxed">
                "{log.reason}"
              </div>

              <div className="flex items-center justify-between text-[11px] text-slate-400 pt-1">
                <div>
                  Benefit:{' '}
                  <span className="text-emerald-400 font-semibold">{log.expected_benefit}</span>
                </div>
                <div>
                  Confidence:{' '}
                  <span className="text-cyan-400 font-bold">{(log.confidence * 100).toFixed(0)}%</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
