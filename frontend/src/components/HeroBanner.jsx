import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Sparkles } from 'lucide-react';
import CampusIllustration from '../assets/CampusIllustration';
import RobotMascot from '../assets/RobotMascot';

export default function HeroBanner() {
  return (
    <section className="relative overflow-hidden rounded-2xl border border-purple-500/30 bg-gradient-to-r from-[#1E1B4B] via-[#312E81] to-[#1D4ED8] p-6 shadow-xl shadow-purple-900/30">
      <div className="relative z-10 grid grid-cols-1 items-center gap-6 lg:grid-cols-12">
        <div className="lg:col-span-6 space-y-3">
          <div className="text-sm font-medium text-slate-200">Welcome to</div>
          <h1 className="text-3xl font-extrabold tracking-tight text-white sm:text-4xl flex items-center gap-2">
            <span>
              Place<span className="bg-gradient-to-r from-purple-300 to-cyan-300 bg-clip-text text-transparent">Trends</span>
            </span>
            <Sparkles className="h-5 w-5 text-cyan-300" />
          </h1>
          <p className="text-sm text-slate-200/90 max-w-md">
            Your AI-Powered Placement Insights Dashboard for MIT Mysore
          </p>
          <div className="pt-1">
            <Link
              to="/analytics"
              className="inline-flex items-center gap-2 rounded-full bg-gradient-to-r from-purple-500 to-blue-500 px-5 py-2.5 text-xs font-semibold text-white shadow-lg shadow-purple-500/30 transition hover:scale-[1.02]"
            >
              <span>Explore Analytics</span>
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </div>

        <div className="lg:col-span-6 flex items-center justify-between gap-2">
          <div className="hidden sm:flex flex-col items-center">
            <CampusIllustration className="w-52 opacity-90" />
            <span className="mt-1 text-xs italic text-cyan-200">Analyze. Plan. Get Placed.</span>
          </div>
          <div className="ml-auto flex items-center justify-center">
            <RobotMascot size={118} />
          </div>
        </div>
      </div>
    </section>
  );
}
