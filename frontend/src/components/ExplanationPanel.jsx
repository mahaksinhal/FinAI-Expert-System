import React from 'react';
import { ArrowLeft, Play, Cpu, CheckCircle2, Info, Layers, Award } from 'lucide-react';

export default function ExplanationPanel({ recommendation, onBack }) {
  if (!recommendation) return null;
  const { explanation_trail, financial_health_score } = recommendation;

  return (
    <div className="max-w-4xl mx-auto space-y-8 animate-fade-in">
      {/* Panel Header */}
      <div className="flex items-center space-x-3 border-b border-gray-100 dark:border-slate-900 pb-5">
        <button
          onClick={onBack}
          className="p-2 border border-gray-200 dark:border-slate-800 text-gray-700 dark:text-gray-300 rounded-xl hover:bg-gray-50 dark:hover:bg-slate-900 transition-colors"
        >
          <ArrowLeft className="w-5 h-5" />
        </button>
        <div>
          <h1 className="text-2xl font-extrabold text-gray-900 dark:text-white tracking-tight">AI Decision Transparency</h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            Step-by-step forwarding audit trail representing decision logic.
          </p>
        </div>
      </div>

      {/* Educational Banner */}
      <div className="p-6 bg-brand-500/5 dark:bg-brand-500/10 rounded-2xl border border-brand-500/15 flex items-start space-x-4">
        <Cpu className="w-8 h-8 text-brand-500 flex-shrink-0 mt-0.5" />
        <div className="space-y-1">
          <h4 className="font-extrabold text-gray-900 dark:text-white text-sm">Forward-Chaining Expert Engine</h4>
          <p className="text-xs text-gray-600 dark:text-gray-300 leading-relaxed">
            Unlike standard deep-learning black boxes, the FinAI Advisory engine uses a dynamic, forward-chaining logical model. 
            It evaluates rules from our database in priority order, deduces intermediate logical facts (e.g. <code>has_adequate_emergency_fund</code>), 
            and cascades evaluations to final asset targets. If two rules recommend competing outcomes, a weighted conflict resolution formula computes a blended portfolio.
          </p>
        </div>
      </div>

      {/* Main Execution Timeline */}
      <div className="space-y-6">
        <h3 className="font-extrabold text-gray-800 dark:text-white text-base flex items-center">
          <Layers className="w-5 h-5 text-brand-500 mr-2" />
          <span>Rule Execution Flow</span>
        </h3>

        {explanation_trail.length === 0 ? (
          <div className="p-8 text-center glass-card rounded-2xl">
            <p className="text-sm text-gray-500">No active rules fired for your profile constraints.</p>
          </div>
        ) : (
          <div className="relative pl-6 border-l-2 border-brand-500/20 space-y-8 ml-3">
            {explanation_trail.map((rule, idx) => (
              <div key={idx} className="relative animate-fade-in" style={{ animationDelay: `${idx * 0.1}s` }}>
                {/* Timeline node icon */}
                <span className="absolute -left-[35px] top-1.5 w-6 h-6 rounded-full bg-brand-600 dark:bg-brand-500 text-white flex items-center justify-center shadow shadow-brand-500/50">
                  <Play className="w-3 h-3 fill-white ml-0.5" />
                </span>

                {/* Main rule execution details card */}
                <div className="glass-card rounded-xl p-5 shadow-sm hover:shadow-md transition-all">
                  <div className="flex flex-col md:flex-row md:items-center justify-between gap-2 border-b border-gray-100 dark:border-slate-850 pb-3 mb-4">
                    <div>
                      <span className="px-2.5 py-0.5 text-[10px] font-bold uppercase tracking-wider bg-brand-500/10 text-brand-600 dark:text-brand-400 rounded-full">
                        {rule.category}
                      </span>
                      <h4 className="font-extrabold text-gray-900 dark:text-white text-base mt-1.5">{rule.rule_name}</h4>
                    </div>
                    <div className="text-right flex items-center space-x-3 text-xs md:text-sm">
                      <span className="text-gray-400">Priority: <strong className="text-gray-700 dark:text-gray-300 font-bold">{rule.priority}</strong></span>
                      <span className="px-2 py-0.5 bg-gray-100 dark:bg-slate-800 text-gray-500 rounded text-xs">Pass {rule.pass}</span>
                    </div>
                  </div>

                  {/* Conditions check box */}
                  <div className="space-y-4">
                    <div>
                      <span className="block text-[10px] font-bold uppercase tracking-wider text-gray-400 mb-2">Evaluated Conditions Met</span>
                      <div className="space-y-2">
                        {rule.triggered_conditions.map((cond, cIdx) => (
                          <div key={cIdx} className="flex items-center space-x-2 text-xs text-gray-600 dark:text-gray-300 font-mono bg-gray-100/50 dark:bg-slate-900/50 px-3 py-2 rounded-lg">
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 flex-shrink-0" />
                            <span>{cond}</span>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Fired actions outcome */}
                    <div>
                      <span className="block text-[10px] font-bold uppercase tracking-wider text-gray-400 mb-2">Resulting Engine Deductions</span>
                      <div className="space-y-2">
                        {rule.explanations.map((exp, eIdx) => (
                          <div key={eIdx} className="text-xs text-gray-700 dark:text-gray-300 leading-relaxed bg-brand-500/5 dark:bg-brand-500/10 border border-brand-500/10 px-3 py-2.5 rounded-lg flex items-start space-x-2">
                            <Info className="w-4 h-4 text-brand-500 flex-shrink-0 mt-0.5" />
                            <span>{exp}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
