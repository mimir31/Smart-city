import React from "react";
import { Activity, Cpu, MapPin, Radio, Clock } from "lucide-react";

interface Props {
  lastUpdated?: string | null;
}

export const CommandCenterBanner: React.FC<Props> = ({ lastUpdated }) => {
  return (
    <div className="relative overflow-hidden rounded-3xl border border-cyan-500/20 bg-gradient-to-r from-slate-950 via-slate-900 to-slate-950 p-7 shadow-2xl">

      <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_right,#0ea5e933,transparent_45%)]" />

      <div className="relative flex items-center justify-between">

        <div className="flex items-center gap-5">

          <div className="rounded-2xl bg-cyan-500/10 p-4">

            <Activity className="w-10 h-10 text-cyan-400"/>

          </div>

          <div>

            <h1 className="text-4xl font-black text-white tracking-tight">

              Smart City Traffic Command Center

            </h1>

            <p className="text-slate-400 mt-2">

              AI Powered Urban Traffic Intelligence Platform

            </p>

          </div>

        </div>

        <div className="grid grid-cols-2 gap-8">

          <div className="text-right">

            <div className="flex items-center justify-end gap-2 text-emerald-400 font-bold">

              <Radio className="w-4 h-4 animate-pulse"/>

              LIVE

            </div>

            <div className="mt-3 flex items-center justify-end gap-2 text-slate-400">

              <MapPin className="w-4 h-4"/>

              Ahmedabad

            </div>

          </div>

          <div className="text-right">

            <div className="flex items-center justify-end gap-2 text-white">

              <Clock className="w-4 h-4"/>

              {lastUpdated ?? "--:--"}

            </div>

            <div className="mt-3 flex items-center justify-end gap-2 text-cyan-400">

              <Cpu className="w-4 h-4"/>

              SUMO • YOLO • FastAPI

            </div>

          </div>

        </div>

      </div>

    </div>
  );
};