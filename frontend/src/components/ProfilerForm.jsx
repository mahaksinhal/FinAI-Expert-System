import React, { useState } from 'react';
import { api } from '../utils/api';
import { ChevronRight, ChevronLeft, Save, Sparkles, Check } from 'lucide-react';

const AVAILABLE_GOALS = [
  'Retirement (NPS/PPF)',
  'Wealth Growth (Mutual Funds)',
  'First Home Purchase',
  'Children\'s Higher Education/Marriage',
  'High-Yield FD Safety Reserves',
  'Tax Saving (Section 80C)',
  'Emergency Cushion Building'
];

export default function ProfilerForm({ initialProfile, onSaveSuccess }) {
  const [step, setStep] = useState(1);
  const [formData, setFormData] = useState({
    age: initialProfile?.age || 30,
    monthly_income: initialProfile?.monthly_income || 5000,
    monthly_expenses: initialProfile?.monthly_expenses || 3000,
    monthly_savings: initialProfile?.monthly_savings || 1000,
    total_savings: initialProfile?.total_savings || 10000,
    debt: initialProfile?.debt || 0,
    risk_appetite: initialProfile?.risk_appetite || 'Medium',
    financial_goals: initialProfile?.financial_goals || [],
    investment_horizon: initialProfile?.investment_horizon || 10,
    existing_equity: initialProfile?.existing_investments?.equity || 0,
    existing_debt: initialProfile?.existing_investments?.debt || 0,
    existing_gold: initialProfile?.existing_investments?.gold || 0,
  });
  
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleInputChange = (field, val) => {
    setFormData(prev => ({
      ...prev,
      [field]: val
    }));
  };

  const handleGoalToggle = (goal) => {
    setFormData(prev => {
      const current = prev.financial_goals;
      const updated = current.includes(goal)
        ? current.filter(g => g !== goal)
        : [...current, goal];
      return { ...prev, financial_goals: updated };
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    
    // Prepare API format
    const payload = {
      age: parseInt(formData.age),
      monthly_income: parseFloat(formData.monthly_income),
      monthly_expenses: parseFloat(formData.monthly_expenses),
      monthly_savings: parseFloat(formData.monthly_savings),
      total_savings: parseFloat(formData.total_savings),
      debt: parseFloat(formData.debt),
      risk_appetite: formData.risk_appetite,
      financial_goals: formData.financial_goals,
      investment_horizon: parseInt(formData.investment_horizon),
      existing_investments: {
        equity: parseFloat(formData.existing_equity),
        debt: parseFloat(formData.existing_debt),
        gold: parseFloat(formData.existing_gold)
      }
    };
    
    try {
      const response = await api.saveProfile(payload);
      onSaveSuccess(response);
    } catch (err) {
      setError(err.message || 'Failed to save financial profile. Please double check values.');
    } finally {
      setLoading(false);
    }
  };

  const validateStep = () => {
    if (step === 1) {
      return formData.age >= 18 && formData.investment_horizon > 0;
    }
    if (step === 2) {
      return formData.monthly_income >= 0 && formData.monthly_expenses >= 0;
    }
    return true;
  };

  return (
    <div className="max-w-3xl mx-auto py-6 animate-fade-in">
      {/* Step Indicators */}
      <div className="flex items-center justify-between mb-8 px-4">
        {[1, 2, 3].map(s => (
          <div key={s} className="flex-1 flex items-center">
            <div className={`w-10 h-10 rounded-full flex items-center justify-center font-bold text-sm transition-all duration-300 ${
              step === s
                ? 'bg-brand-600 text-white shadow-lg shadow-brand-600/30 scale-110'
                : step > s
                ? 'bg-emerald-500 text-white'
                : 'bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 text-gray-400'
            }`}>
              {step > s ? <Check className="w-5 h-5" /> : s}
            </div>
            {s < 3 && (
              <div className={`flex-1 h-0.5 mx-4 transition-colors duration-500 ${
                step > s ? 'bg-emerald-500' : 'bg-gray-200 dark:bg-slate-850'
              }`} />
            )}
          </div>
        ))}
      </div>

      <div className="glass-card rounded-2xl p-8 shadow-xl">
        <div className="mb-6">
          <h2 className="text-xl font-extrabold text-gray-900 dark:text-white flex items-center">
            <Sparkles className="w-5 h-5 text-brand-500 mr-2" />
            {step === 1 && 'Financial Basics & Horizon'}
            {step === 2 && 'Budget, Cash Flow & Savings'}
            {step === 3 && 'Financial Objectives & Portfolio'}
          </h2>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
            {step === 1 && 'Establish your core investment demographics and risk profile.'}
            {step === 2 && 'Configure your recurring cash inflow, spending structure, and cushions.'}
            {step === 3 && 'Pick your wealth objectives and outline current holdings.'}
          </p>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 dark:bg-red-950/20 border-l-4 border-red-500 rounded text-red-700 dark:text-red-400 text-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          {/* STEP 1: BASICS */}
          {step === 1 && (
            <div className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Age (Years)</label>
                  <input
                    type="number"
                    min="18"
                    max="120"
                    required
                    value={formData.age}
                    onChange={(e) => handleInputChange('age', e.target.value)}
                    className="w-full px-4 py-3 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-brand-500 text-gray-900 dark:text-white outline-none transition-all"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Investment Horizon (Years)</label>
                  <input
                    type="number"
                    min="1"
                    max="80"
                    required
                    value={formData.investment_horizon}
                    onChange={(e) => handleInputChange('investment_horizon', e.target.value)}
                    className="w-full px-4 py-3 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-brand-500 text-gray-900 dark:text-white outline-none transition-all"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Risk Appetite</label>
                <div className="grid grid-cols-3 gap-4">
                  {['Low', 'Medium', 'High'].map(risk => (
                    <button
                      key={risk}
                      type="button"
                      onClick={() => handleInputChange('risk_appetite', risk)}
                      className={`py-4 px-6 rounded-xl font-semibold border-2 transition-all text-center flex flex-col items-center justify-center ${
                        formData.risk_appetite === risk
                          ? 'border-brand-600 bg-brand-500/5 text-brand-600 dark:text-brand-400 dark:border-brand-500'
                          : 'border-gray-200 dark:border-slate-800 hover:border-gray-300 text-gray-600 dark:text-gray-400'
                      }`}
                    >
                      <span className="text-base">{risk}</span>
                      <span className="text-xs font-normal text-gray-400 dark:text-gray-500 mt-1">
                        {risk === 'Low' && 'Capital Preservation'}
                        {risk === 'Medium' && 'Balanced Growth'}
                        {risk === 'High' && 'Maximum Compound'}
                      </span>
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* STEP 2: BUDGET & CASH FLOW */}
          {step === 2 && (
            <div className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Net Monthly Income (₹)</label>
                  <input
                    type="number"
                    min="0"
                    required
                    value={formData.monthly_income}
                    onChange={(e) => handleInputChange('monthly_income', e.target.value)}
                    className="w-full px-4 py-3 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-brand-500 text-gray-900 dark:text-white outline-none transition-all"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Monthly Expenses (₹)</label>
                  <input
                    type="number"
                    min="0"
                    required
                    value={formData.monthly_expenses}
                    onChange={(e) => handleInputChange('monthly_expenses', e.target.value)}
                    className="w-full px-4 py-3 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-brand-500 text-gray-900 dark:text-white outline-none transition-all"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Monthly Savings Contribution (₹)</label>
                  <input
                    type="number"
                    min="0"
                    required
                    value={formData.monthly_savings}
                    onChange={(e) => handleInputChange('monthly_savings', e.target.value)}
                    className="w-full px-4 py-3 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-brand-500 text-gray-900 dark:text-white outline-none transition-all"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Liquid Savings Bank Balance (₹)</label>
                  <input
                    type="number"
                    min="0"
                    required
                    value={formData.total_savings}
                    onChange={(e) => handleInputChange('total_savings', e.target.value)}
                    className="w-full px-4 py-3 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-brand-500 text-gray-900 dark:text-white outline-none transition-all"
                    placeholder="Emergency Fund Cash"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Outstanding Debt / Liabilities (₹)</label>
                  <input
                    type="number"
                    min="0"
                    value={formData.debt}
                    onChange={(e) => handleInputChange('debt', e.target.value)}
                    className="w-full px-4 py-3 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-brand-500 text-gray-900 dark:text-white outline-none transition-all"
                    placeholder="Credit cards, loans, mortgages"
                  />
                </div>
              </div>
            </div>
          )}

          {/* STEP 3: OBJECTIVES & EXISTING PORTFOLIO */}
          {step === 3 && (
            <div className="space-y-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Primary Financial Goals</label>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {AVAILABLE_GOALS.map(goal => {
                    const isChecked = formData.financial_goals.includes(goal);
                    return (
                      <button
                        key={goal}
                        type="button"
                        onClick={() => handleGoalToggle(goal)}
                        className={`flex items-center space-x-3 px-4 py-3 border rounded-xl text-left text-sm transition-all ${
                          isChecked
                            ? 'border-brand-600 bg-brand-500/5 text-brand-700 dark:text-brand-300 dark:border-brand-500'
                            : 'border-gray-200 dark:border-slate-800 text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-slate-900'
                        }`}
                      >
                        <div className={`w-5 h-5 rounded flex items-center justify-center border transition-all ${
                          isChecked ? 'bg-brand-600 border-brand-600 text-white' : 'border-gray-300 dark:border-slate-700'
                        }`}>
                          {isChecked && <Check className="w-3.5 h-3.5" />}
                        </div>
                        <span>{goal}</span>
                      </button>
                    );
                  })}
                </div>
              </div>

              <div>
                <h3 className="text-sm font-semibold uppercase tracking-wider text-gray-500 dark:text-gray-400 mb-3">Existing Investments</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div>
                    <label className="block text-xs text-gray-500 dark:text-gray-400 mb-2">Equity Stocks & Funds (₹)</label>
                    <input
                      type="number"
                      min="0"
                      value={formData.existing_equity}
                      onChange={(e) => handleInputChange('existing_equity', e.target.value)}
                      className="w-full px-4 py-3 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-brand-500 text-gray-900 dark:text-white outline-none transition-all"
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-gray-500 dark:text-gray-400 mb-2">Debt Securities & Bonds (₹)</label>
                    <input
                      type="number"
                      min="0"
                      value={formData.existing_debt}
                      onChange={(e) => handleInputChange('existing_debt', e.target.value)}
                      className="w-full px-4 py-3 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-brand-500 text-gray-900 dark:text-white outline-none transition-all"
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-gray-500 dark:text-gray-400 mb-2">Physical or Paper Gold (₹)</label>
                    <input
                      type="number"
                      min="0"
                      value={formData.existing_gold}
                      onChange={(e) => handleInputChange('existing_gold', e.target.value)}
                      className="w-full px-4 py-3 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-brand-500 text-gray-900 dark:text-white outline-none transition-all"
                    />
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Navigation Controls */}
          <div className="flex items-center justify-between border-t border-gray-100 dark:border-slate-900 mt-8 pt-6">
            <button
              type="button"
              disabled={step === 1}
              onClick={() => setStep(prev => prev - 1)}
              className="px-5 py-3 border border-gray-200 dark:border-slate-800 text-gray-700 dark:text-gray-300 rounded-xl font-medium flex items-center space-x-2 hover:bg-gray-50 dark:hover:bg-slate-900 transition-all disabled:opacity-30 disabled:cursor-not-allowed"
            >
              <ChevronLeft className="w-4 h-4" />
              <span>Back</span>
            </button>

            {step < 3 ? (
              <button
                type="button"
                disabled={!validateStep()}
                onClick={() => setStep(prev => prev + 1)}
                className="px-5 py-3 bg-brand-600 hover:bg-brand-700 text-white rounded-xl font-semibold flex items-center space-x-2 hover:shadow-lg hover:shadow-brand-600/10 transition-all disabled:opacity-50"
              >
                <span>Continue</span>
                <ChevronRight className="w-4 h-4" />
              </button>
            ) : (
              <button
                type="submit"
                disabled={loading || formData.financial_goals.length === 0}
                className="px-6 py-3 bg-brand-600 hover:bg-brand-700 text-white rounded-xl font-semibold flex items-center space-x-2 hover:shadow-lg hover:shadow-brand-600/10 transition-all disabled:opacity-50"
              >
                <Save className="w-4 h-4" />
                <span>{loading ? 'Analyzing Profile...' : 'Save & Analyze'}</span>
              </button>
            )}
          </div>
        </form>
      </div>
    </div>
  );
}
