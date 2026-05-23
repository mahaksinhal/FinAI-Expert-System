import React from 'react';
import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip, Legend } from 'recharts';
import { Download, AlertTriangle, FileText, Compass, TrendingUp, DollarSign, PiggyBank, Briefcase } from 'lucide-react';
import { api } from '../utils/api';

const ASSET_COLORS = {
  'Equity': '#4f46e5',               // Electric Indigo
  'Debt': '#0d9488',                 // Deep Teal
  'Gold': '#fbbf24',                 // Amber Gold
  'Cash/Emergency Fund': '#64748b'   // Slate Gray
};

export default function Dashboard({ profile, recommendation, onReAnalyze, onShowExplanation }) {
  if (!profile || !recommendation) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center animate-fade-in">
        <Compass className="w-16 h-16 text-brand-500 mb-4 animate-bounce" />
        <h3 className="text-xl font-bold text-gray-900 dark:text-white">No active recommendation</h3>
        <p className="text-gray-500 dark:text-gray-400 max-w-sm mt-1">
          Complete your financial profiler to let the AI expert system generate a personalized plan.
        </p>
      </div>
    );
  }

  const { financial_health_score, asset_allocation, specific_recommendations, id: recId } = recommendation;
  
  // Format data for Recharts Pie
  const chartData = Object.entries(asset_allocation)
    .filter(([_, value]) => value > 0)
    .map(([key, value]) => ({
      name: key,
      value: parseFloat(value)
    }));

  const handleDownloadPDF = () => {
    const url = api.exportReportUrl(recId);
    window.open(url, '_blank');
  };

  // Determine score details
  let scoreColorClass = 'text-emerald-500';
  let scoreBadgeClass = 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400';
  let scoreStatus = 'Strong';
  if (financial_health_score < 50) {
    scoreColorClass = 'text-red-500';
    scoreBadgeClass = 'bg-red-500/10 text-red-600 dark:text-red-400';
    scoreStatus = 'Critical';
  } else if (financial_health_score < 80) {
    scoreColorClass = 'text-amber-500';
    scoreBadgeClass = 'bg-amber-500/10 text-amber-600 dark:text-amber-400';
    scoreStatus = 'Moderate';
  }

  // Pre-calculated cash margins with strict Indian localization and safety check guards
  const savingsRate = profile.monthly_income > 0 
    ? ((profile.monthly_savings / profile.monthly_income) * 100).toFixed(0) 
    : 0;
  const emergencyMonths = profile.monthly_expenses > 0 
    ? (profile.total_savings / profile.monthly_expenses).toFixed(1) 
    : 0;
  const dti = profile.monthly_income > 0 
    ? (((profile.debt * 0.01) / profile.monthly_income) * 100).toFixed(0) 
    : 0;

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Top Banner Dashboard Actions */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-gray-100 dark:border-slate-900 pb-5">
        <div>
          <h1 className="text-2xl font-extrabold text-gray-900 dark:text-white tracking-tight">Financial Dashboard</h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            Real-time rule evaluations & asset allocation advisory.
          </p>
        </div>
        <div className="flex items-center space-x-3">
          <button
            onClick={onReAnalyze}
            className="px-4 py-2.5 text-sm font-semibold border border-gray-200 dark:border-slate-800 text-gray-700 dark:text-gray-300 rounded-xl hover:bg-gray-50 dark:hover:bg-slate-900 transition-all"
          >
            Edit Profile
          </button>
          <button
            onClick={handleDownloadPDF}
            className="px-4 py-2.5 bg-brand-600 hover:bg-brand-700 text-white font-semibold rounded-xl flex items-center space-x-2 shadow-lg shadow-brand-600/10 hover:shadow-brand-700/20 transition-all text-sm"
          >
            <Download className="w-4 h-4" />
            <span>Download PDF</span>
          </button>
        </div>
      </div>

      {/* Grid: Core Stats Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        {/* Health Score Card */}
        <div className="glass-card rounded-2xl p-6 shadow-md flex flex-col justify-between border-l-4 border-brand-500">
          <div className="flex items-center justify-between mb-4">
            <span className="text-xs font-semibold uppercase tracking-wider text-gray-400">Health Index</span>
            <span className={`px-2 py-0.5 text-xs font-bold rounded-full ${scoreBadgeClass}`}>{scoreStatus}</span>
          </div>
          <div className="flex items-baseline space-x-2 my-2">
            <span className={`text-4xl font-extrabold tracking-tight ${scoreColorClass}`}>{financial_health_score}</span>
            <span className="text-gray-400 dark:text-gray-500 text-sm">/ 100</span>
          </div>
          <p className="text-xs text-gray-400 dark:text-gray-500 mt-2">
            Aggregate metric of reserves, savings rate, and portfolio liabilities.
          </p>
        </div>

        {/* Savings Rate Card */}
        <div className="glass-card rounded-2xl p-6 shadow-md flex flex-col justify-between">
          <div className="flex items-center justify-between mb-4">
            <span className="text-xs font-semibold uppercase tracking-wider text-gray-400">Savings Rate</span>
            <PiggyBank className="w-5 h-5 text-gray-400" />
          </div>
          <div className="flex items-baseline space-x-1 my-2">
            <span className="text-3xl font-extrabold text-gray-900 dark:text-white">{savingsRate}%</span>
            <span className="text-xs text-gray-400">of net income</span>
          </div>
          <p className="text-xs text-gray-400 dark:text-gray-500 mt-2">
            Recommended benchmark is 20%+. Net savings: ₹{profile.monthly_savings ? profile.monthly_savings.toLocaleString() : 0}/mo.
          </p>
        </div>

        {/* Emergency Reserves Card */}
        <div className="glass-card rounded-2xl p-6 shadow-md flex flex-col justify-between">
          <div className="flex items-center justify-between mb-4">
            <span className="text-xs font-semibold uppercase tracking-wider text-gray-400">Emergency Cushion</span>
            <DollarSign className="w-5 h-5 text-gray-400" />
          </div>
          <div className="flex items-baseline space-x-1 my-2">
            <span className="text-3xl font-extrabold text-gray-900 dark:text-white">{emergencyMonths}</span>
            <span className="text-xs text-gray-400">months covered</span>
          </div>
          <p className="text-xs text-gray-400 dark:text-gray-500 mt-2">
            Recommended reserve is 6 months. Total liquid reserves: ₹{profile.total_savings ? profile.total_savings.toLocaleString() : 0}.
          </p>
        </div>

        {/* Debt-to-income Card */}
        <div className="glass-card rounded-2xl p-6 shadow-md flex flex-col justify-between">
          <div className="flex items-center justify-between mb-4">
            <span className="text-xs font-semibold uppercase tracking-wider text-gray-400">Debt Pressure</span>
            <Briefcase className="w-5 h-5 text-gray-400" />
          </div>
          <div className="flex items-baseline space-x-1 my-2">
            <span className="text-3xl font-extrabold text-gray-900 dark:text-white">{dti}%</span>
            <span className="text-xs text-gray-400">monthly service ratio</span>
          </div>
          <p className="text-xs text-gray-400 dark:text-gray-500 mt-2">
            Calculated DTI ratio. Safety limit is 36%. Total outstanding debt: ₹{profile.debt ? profile.debt.toLocaleString() : 0}.
          </p>
        </div>
      </div>

      {/* Main Analytics Section: Chart vs Advice */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Blended Portfolio Donut Chart Card */}
        <div className="lg:col-span-2 glass-card rounded-2xl p-6 shadow-md flex flex-col">
          <div className="flex items-center justify-between border-b border-gray-100 dark:border-slate-900 pb-3 mb-6">
            <h3 className="font-extrabold text-gray-900 dark:text-white text-base">Recommended Asset Allocation</h3>
            <span className="text-xs text-brand-600 dark:text-brand-400 font-semibold uppercase tracking-wider">AI Weighted blend</span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 items-center flex-1">
            <div className="h-64 relative">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={chartData}
                    cx="50%"
                    cy="50%"
                    innerRadius={65}
                    outerRadius={85}
                    paddingAngle={4}
                    dataKey="value"
                  >
                    {chartData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={ASSET_COLORS[entry.name] || '#94a3b8'} />
                    ))}
                  </Pie>
                  <Tooltip 
                    formatter={(value) => [`${value}%`, 'Allocation']}
                    contentStyle={{ borderRadius: '12px', background: '#0f172a', color: '#fff', border: 'none' }}
                  />
                </PieChart>
              </ResponsiveContainer>
              <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
                <span className="text-xs text-gray-400 font-semibold uppercase">Investable</span>
                <span className="text-xl font-black text-gray-800 dark:text-white mt-1">₹{profile.monthly_savings ? profile.monthly_savings.toLocaleString() : 0} / mo</span>
              </div>
            </div>

            <div className="space-y-4">
              {Object.entries(asset_allocation).map(([asset, percent]) => {
                const targetValue = (profile.monthly_savings * (percent / 100)).toFixed(0);
                return (
                  <div key={asset} className="flex items-center justify-between p-3 rounded-xl hover:bg-gray-100/50 dark:hover:bg-slate-900/50 transition-colors">
                    <div className="flex items-center space-x-3">
                      <div className="w-3.5 h-3.5 rounded-full" style={{ backgroundColor: ASSET_COLORS[asset] }} />
                      <span className="text-sm font-semibold text-gray-700 dark:text-gray-300">{asset}</span>
                    </div>
                    <div className="text-right">
                      <span className="text-sm font-extrabold text-gray-900 dark:text-white">{percent}%</span>
                      <span className="block text-[11px] text-gray-400 dark:text-gray-500 mt-0.5">₹{targetValue}/mo</span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Advisory Bulletins & specific cards */}
        <div className="glass-card rounded-2xl p-6 shadow-md flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between border-b border-gray-100 dark:border-slate-900 pb-3 mb-5">
              <h3 className="font-extrabold text-gray-900 dark:text-white text-base">Expert Advisory</h3>
              <TrendingUp className="w-4 h-4 text-brand-500" />
            </div>

            <div className="space-y-4 max-h-[300px] overflow-y-auto pr-1">
              {specific_recommendations.length > 0 ? (
                specific_recommendations.map((rec, index) => (
                  <div key={index} className="p-4 bg-white dark:bg-slate-900 border border-gray-100 dark:border-slate-900 rounded-xl flex items-start space-x-3 shadow-sm hover:shadow transition-shadow">
                    <div className="w-1.5 h-1.5 rounded-full bg-brand-500 mt-2 flex-shrink-0" />
                    <p className="text-xs text-gray-600 dark:text-gray-300 leading-relaxed font-medium">{rec}</p>
                  </div>
                ))
              ) : (
                <div className="p-4 bg-brand-500/5 rounded-xl text-center">
                  <p className="text-xs text-gray-500 dark:text-gray-400">All portfolio assets are fully optimized.</p>
                </div>
              )}
            </div>
          </div>

          <button
            onClick={onShowExplanation}
            className="w-full mt-6 py-3 bg-brand-500/10 hover:bg-brand-500/20 text-brand-700 dark:text-brand-400 rounded-xl font-bold flex items-center justify-center space-x-2 border border-brand-500/20 transition-all text-xs uppercase tracking-wider"
          >
            <FileText className="w-4 h-4" />
            <span>Explain AI Decisions</span>
          </button>
        </div>
      </div>
    </div>
  );
}
