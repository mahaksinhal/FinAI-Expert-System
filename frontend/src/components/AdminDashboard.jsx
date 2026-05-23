import React, { useState, useEffect } from 'react';
import { api } from '../utils/api';
import { Plus, Edit2, Trash2, Shield, Settings, Activity, Clipboard, Check, X, ShieldAlert } from 'lucide-react';

const RULE_FIELDS = ['age', 'horizon', 'risk_appetite', 'savings_rate', 'debt_to_income_ratio', 'emergency_fund_months'];
const RULE_OPERATORS = ['<', '<=', '>', '>=', '==', '!='];
const ACTION_TYPES = ['recommend', 'set_fact'];
const ASSET_TYPES = ['Equity', 'Debt', 'Gold', 'Cash/Emergency Fund', 'Savings Suggestion', 'Emergency Fund Suggestion', 'Debt Payoff Strategy'];

export default function AdminDashboard() {
  const [stats, setStats] = useState(null);
  const [rules, setRules] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  // Rule Editor Modal State
  const [isEditing, setIsEditing] = useState(false);
  const [activeRuleId, setActiveRuleId] = useState(null); // null if adding new
  const [ruleForm, setRuleForm] = useState({
    name: '',
    category: 'Risk Appetite',
    description: '',
    priority: 50,
    conditions: [{ field: 'age', operator: '>', value: '30' }],
    actions: [{ type: 'recommend', investment_type: 'Equity', allocation: 50, confidence: 1.0, reason: '' }],
    is_active: true
  });

  const loadDashboardData = async () => {
    setLoading(true);
    try {
      const rulesData = await api.getRules();
      const statsData = await api.getAdminStats();
      const audits = await api.getAuditLogs();
      
      setRules(rulesData);
      setStats(statsData);
      setAuditLogs(audits);
    } catch (err) {
      setError(err.message || 'Failed to retrieve administrator metrics.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboardData();
  }, []);

  // Modal handlers
  const openNewRuleModal = () => {
    setActiveRuleId(null);
    setRuleForm({
      name: '',
      category: 'Asset Allocation',
      description: '',
      priority: 50,
      conditions: [{ field: 'age', operator: '>', value: '30' }],
      actions: [{ type: 'recommend', investment_type: 'Equity', allocation: 50, confidence: 1.0, reason: '' }],
      is_active: true
    });
    setIsEditing(true);
  };

  const openEditRuleModal = (rule) => {
    setActiveRuleId(rule.id);
    setRuleForm({
      name: rule.name,
      category: rule.category,
      description: rule.description,
      priority: rule.priority,
      conditions: rule.conditions,
      actions: rule.actions,
      is_active: rule.is_active
    });
    setIsEditing(true);
  };

  const handleConditionChange = (idx, key, val) => {
    setRuleForm(prev => {
      const updatedConds = [...prev.conditions];
      updatedConds[idx] = { ...updatedConds[idx], [key]: val };
      return { ...prev, conditions: updatedConds };
    });
  };

  const addCondition = () => {
    setRuleForm(prev => ({
      ...prev,
      conditions: [...prev.conditions, { field: 'age', operator: '>', value: '30' }]
    }));
  };

  const removeCondition = (idx) => {
    setRuleForm(prev => ({
      ...prev,
      conditions: prev.conditions.filter((_, i) => i !== idx)
    }));
  };

  const handleActionChange = (idx, key, val) => {
    setRuleForm(prev => {
      const updatedActions = [...prev.actions];
      updatedActions[idx] = { ...updatedActions[idx], [key]: val };
      return { ...prev, actions: updatedActions };
    });
  };

  const addAction = () => {
    setRuleForm(prev => ({
      ...prev,
      actions: [...prev.actions, { type: 'recommend', investment_type: 'Equity', allocation: 50, confidence: 1.0, reason: '' }]
    }));
  };

  const removeAction = (idx) => {
    setRuleForm(prev => ({
      ...prev,
      actions: prev.actions.filter((_, i) => i !== idx)
    }));
  };

  const handleSaveRule = async (e) => {
    e.preventDefault();
    setError('');
    
    // Formatting condition values to numbers where applicable
    const parsedConditions = ruleForm.conditions.map(c => {
      let val = c.value;
      if (typeof val === 'string' && !isNaN(val) && val.trim() !== '') {
        val = val.includes('.') ? parseFloat(val) : parseInt(val);
      }
      return { ...c, value: val };
    });

    const parsedActions = ruleForm.actions.map(a => {
      const action = { ...a };
      if (action.allocation !== undefined) action.allocation = parseFloat(action.allocation);
      if (action.confidence !== undefined) action.confidence = parseFloat(action.confidence);
      return action;
    });

    const payload = {
      ...ruleForm,
      conditions: parsedConditions,
      actions: parsedActions
    };

    try {
      if (activeRuleId) {
        await api.updateRule(activeRuleId, payload);
      } else {
        await api.createRule(payload);
      }
      setIsEditing(false);
      loadDashboardData();
    } catch (err) {
      setError(err.message || 'Failed to save financial rule. Please check expressions.');
    }
  };

  const handleDeleteRule = async (ruleId) => {
    if (!window.confirm('Are you sure you want to permanently delete this rule?')) return;
    try {
      await api.deleteRule(ruleId);
      loadDashboardData();
    } catch (err) {
      setError(err.message || 'Failed to delete rule.');
    }
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <Activity className="w-10 h-10 text-brand-600 animate-spin mb-4" />
        <p className="text-gray-500">Retrieving system-wide administrator metrics...</p>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Dashboard Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-gray-100 dark:border-slate-900 pb-5">
        <div>
          <h1 className="text-2xl font-extrabold text-gray-900 dark:text-white tracking-tight flex items-center">
            <Shield className="w-6 h-6 text-brand-600 mr-2" />
            <span>Administrator Console</span>
          </h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            Control forward-chaining rules, priorities, and audit system logs.
          </p>
        </div>
        <button
          onClick={openNewRuleModal}
          className="px-4 py-2.5 bg-brand-600 hover:bg-brand-700 text-white font-semibold rounded-xl flex items-center space-x-2 shadow-lg shadow-brand-600/10 hover:shadow-brand-700/20 transition-all text-sm"
        >
          <Plus className="w-4.5 h-4.5" />
          <span>Add Custom Rule</span>
        </button>
      </div>

      {error && (
        <div className="p-4 bg-red-50 dark:bg-red-950/20 border-l-4 border-red-500 rounded text-red-700 dark:text-red-400 text-sm flex items-start space-x-2">
          <ShieldAlert className="w-5 h-5 flex-shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}

      {/* Stats Counter Row */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="glass-card rounded-2xl p-6 shadow shadow-gray-100 dark:shadow-none">
            <span className="text-xs font-bold uppercase tracking-wider text-gray-400">Total Users</span>
            <h3 className="text-3xl font-black text-gray-900 dark:text-white mt-2">{stats.total_users}</h3>
          </div>
          <div className="glass-card rounded-2xl p-6 shadow shadow-gray-100 dark:shadow-none">
            <span className="text-xs font-bold uppercase tracking-wider text-gray-400">Active Rules</span>
            <h3 className="text-3xl font-black text-gray-900 dark:text-white mt-2">{stats.total_rules}</h3>
          </div>
          <div className="glass-card rounded-2xl p-6 shadow shadow-gray-100 dark:shadow-none">
            <span className="text-xs font-bold uppercase tracking-wider text-gray-400">Advisory Runs</span>
            <h3 className="text-3xl font-black text-gray-900 dark:text-white mt-2">{stats.total_recommendations}</h3>
          </div>
        </div>
      )}

      {/* Main Rules grid & Audit logs */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Rules CRUD Panel */}
        <div className="lg:col-span-2 space-y-4">
          <h3 className="font-extrabold text-gray-900 dark:text-white text-base flex items-center">
            <Settings className="w-5 h-5 text-brand-600 mr-2" />
            <span>Active Expert Rules Database</span>
          </h3>

          <div className="space-y-4">
            {rules.map(rule => (
              <div key={rule.id} className="glass-card rounded-2xl p-6 shadow-sm border border-gray-100 dark:border-slate-900/50 flex flex-col justify-between hover:shadow transition-shadow">
                <div className="flex items-start justify-between">
                  <div>
                    <span className="px-2.5 py-0.5 text-[10px] font-bold uppercase tracking-wider bg-brand-500/10 text-brand-600 dark:text-brand-400 rounded-full">
                      {rule.category}
                    </span>
                    <h4 className="font-extrabold text-gray-900 dark:text-white text-base mt-2">{rule.name}</h4>
                    <p className="text-xs text-gray-500 dark:text-gray-400 mt-1 max-w-xl">{rule.description}</p>
                  </div>
                  <div className="flex items-center space-x-2">
                    <button
                      onClick={() => openEditRuleModal(rule)}
                      className="p-2 bg-gray-100 dark:bg-slate-800 hover:bg-gray-200 text-gray-600 dark:text-gray-400 rounded-lg transition-colors"
                    >
                      <Edit2 className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => handleDeleteRule(rule.id)}
                      className="p-2 bg-red-500/5 hover:bg-red-500/10 text-red-600 rounded-lg transition-colors"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>

                <div className="border-t border-gray-100 dark:border-slate-900/80 mt-4 pt-4 flex flex-wrap items-center justify-between text-xs text-gray-400 gap-3">
                  <div className="flex items-center space-x-4">
                    <span>Priority: <strong className="text-gray-700 dark:text-gray-300 font-bold">{rule.priority}</strong></span>
                    <span>Trigger Count: <strong className="text-brand-600 dark:text-brand-400 font-extrabold">{rule.trigger_count}</strong></span>
                  </div>
                  <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${rule.is_active ? 'bg-emerald-500/10 text-emerald-600' : 'bg-gray-100 text-gray-500'}`}>
                    {rule.is_active ? 'Active' : 'Inactive'}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Audit Logs sidebar */}
        <div className="space-y-4">
          <h3 className="font-extrabold text-gray-900 dark:text-white text-base flex items-center">
            <Clipboard className="w-5 h-5 text-brand-600 mr-2" />
            <span>System Audit Logs</span>
          </h3>

          <div className="glass-card rounded-2xl p-6 shadow-sm max-h-[600px] overflow-y-auto space-y-4">
            {auditLogs.map(log => (
              <div key={log.id} className="p-3.5 bg-white dark:bg-slate-900 border border-gray-100 dark:border-slate-850 rounded-xl space-y-1">
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-bold uppercase tracking-wider text-brand-600 dark:text-brand-400">
                    {log.action}
                  </span>
                  <span className="text-[10px] text-gray-400">
                    {new Date(log.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>
                <p className="text-xs text-gray-600 dark:text-gray-300 leading-normal font-medium">{log.details}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Editor Modal Overlay */}
      {isEditing && (
        <div className="fixed inset-0 bg-slate-950/40 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white dark:bg-slate-950 border border-gray-100 dark:border-slate-900 rounded-2xl w-full max-w-3xl shadow-2xl p-6 overflow-y-auto max-h-[90%] space-y-6">
            <div className="flex items-center justify-between border-b border-gray-100 dark:border-slate-900 pb-3">
              <h3 className="text-lg font-black text-gray-900 dark:text-white">
                {activeRuleId ? 'Edit Rule Matrix' : 'Create Custom Rule Template'}
              </h3>
              <button
                onClick={() => setIsEditing(false)}
                className="p-1.5 hover:bg-gray-100 dark:hover:bg-slate-900 rounded-lg text-gray-400"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleSaveRule} className="space-y-6 text-sm">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold uppercase tracking-wider text-gray-400 mb-1.5">Rule Name</label>
                  <input
                    type="text"
                    required
                    value={ruleForm.name}
                    onChange={(e) => setRuleForm(prev => ({ ...prev, name: e.target.value }))}
                    className="w-full px-4 py-2.5 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-brand-500 text-gray-900 dark:text-white outline-none"
                    placeholder="E.g., Senior Debt Shift"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold uppercase tracking-wider text-gray-400 mb-1.5">Category</label>
                  <select
                    value={ruleForm.category}
                    onChange={(e) => setRuleForm(prev => ({ ...prev, category: e.target.value }))}
                    className="w-full px-4 py-2.5 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-brand-500 text-gray-900 dark:text-white outline-none"
                  >
                    <option value="Emergency Fund">Emergency Fund</option>
                    <option value="Debt">Debt</option>
                    <option value="Savings Behavior">Savings Behavior</option>
                    <option value="Risk Appetite">Risk Appetite</option>
                    <option value="Age Optimization">Age Optimization</option>
                    <option value="Horizon Optimization">Horizon Optimization</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-gray-400 mb-1.5">Description</label>
                <textarea
                  required
                  value={ruleForm.description}
                  onChange={(e) => setRuleForm(prev => ({ ...prev, description: e.target.value }))}
                  className="w-full px-4 py-2 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-brand-500 text-gray-900 dark:text-white outline-none h-16"
                  placeholder="Summarize when this rule fires and its outcome..."
                />
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold uppercase tracking-wider text-gray-400 mb-1.5">Priority Rank</label>
                  <input
                    type="number"
                    min="1"
                    max="100"
                    required
                    value={ruleForm.priority}
                    onChange={(e) => setRuleForm(prev => ({ ...prev, priority: parseInt(e.target.value) }))}
                    className="w-full px-4 py-2.5 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-brand-500 text-gray-900 dark:text-white outline-none"
                  />
                </div>
                <div className="flex items-center space-x-2 pt-6">
                  <input
                    type="checkbox"
                    id="isActiveCheck"
                    checked={ruleForm.is_active}
                    onChange={(e) => setRuleForm(prev => ({ ...prev, is_active: e.target.checked }))}
                    className="w-4.5 h-4.5 text-brand-600 focus:ring-brand-500 border-gray-300 dark:border-slate-800 rounded"
                  />
                  <label htmlFor="isActiveCheck" className="text-gray-700 dark:text-gray-300 font-medium">Activate Rule</label>
                </div>
              </div>

              {/* Conditions Builder */}
              <div className="border-t border-gray-100 dark:border-slate-900/80 pt-4 space-y-4">
                <div className="flex items-center justify-between">
                  <span className="block text-xs font-bold uppercase tracking-wider text-gray-400">Antecedents (IF Conditions)</span>
                  <button
                    type="button"
                    onClick={addCondition}
                    className="text-xs font-bold text-brand-600 dark:text-brand-400 hover:underline"
                  >
                    + Add Condition
                  </button>
                </div>

                <div className="space-y-3">
                  {ruleForm.conditions.map((cond, idx) => (
                    <div key={idx} className="flex flex-wrap items-center gap-3 bg-gray-55 dark:bg-slate-900/50 p-3 rounded-xl border border-gray-100 dark:border-slate-900/50">
                      <select
                        value={cond.field}
                        onChange={(e) => handleConditionChange(idx, 'field', e.target.value)}
                        className="px-3 py-2 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-lg text-xs"
                      >
                        {RULE_FIELDS.map(f => <option key={f} value={f}>{f}</option>)}
                      </select>
                      <select
                        value={cond.operator}
                        onChange={(e) => handleConditionChange(idx, 'operator', e.target.value)}
                        className="px-3 py-2 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-lg text-xs"
                      >
                        {RULE_OPERATORS.map(o => <option key={o} value={o}>{o}</option>)}
                      </select>
                      <input
                        type="text"
                        required
                        value={cond.value}
                        onChange={(e) => handleConditionChange(idx, 'value', e.target.value)}
                        className="px-3 py-2 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-lg text-xs flex-1"
                        placeholder="E.g., 30 or 'High'"
                      />
                      {ruleForm.conditions.length > 1 && (
                        <button
                          type="button"
                          onClick={() => removeCondition(idx)}
                          className="p-2 text-red-500 hover:bg-red-500/10 rounded-lg"
                        >
                          <X className="w-4 h-4" />
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* Actions Builder */}
              <div className="border-t border-gray-100 dark:border-slate-900/80 pt-4 space-y-4">
                <div className="flex items-center justify-between">
                  <span className="block text-xs font-bold uppercase tracking-wider text-gray-400">Consequents (THEN Actions)</span>
                  <button
                    type="button"
                    onClick={addAction}
                    className="text-xs font-bold text-brand-600 dark:text-brand-400 hover:underline"
                  >
                    + Add Action
                  </button>
                </div>

                <div className="space-y-4">
                  {ruleForm.actions.map((action, idx) => (
                    <div key={idx} className="bg-gray-55 dark:bg-slate-900/50 p-4 rounded-xl border border-gray-100 dark:border-slate-900/50 space-y-3">
                      <div className="flex flex-wrap items-center gap-3">
                        <select
                          value={action.type}
                          onChange={(e) => handleActionChange(idx, 'type', e.target.value)}
                          className="px-3 py-2 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-lg text-xs"
                        >
                          {ACTION_TYPES.map(t => <option key={t} value={t}>{t}</option>)}
                        </select>
                        
                        {action.type === 'recommend' ? (
                          <>
                            <select
                              value={action.investment_type}
                              onChange={(e) => handleActionChange(idx, 'investment_type', e.target.value)}
                              className="px-3 py-2 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-lg text-xs"
                            >
                              {ASSET_TYPES.map(a => <option key={a} value={a}>{a}</option>)}
                            </select>
                            <input
                              type="number"
                              min="0"
                              max="100"
                              required
                              value={action.allocation}
                              onChange={(e) => handleActionChange(idx, 'allocation', e.target.value)}
                              className="px-3 py-2 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-lg text-xs w-20"
                              placeholder="Alloc %"
                            />
                            <input
                              type="number"
                              step="0.05"
                              min="0"
                              max="1"
                              required
                              value={action.confidence}
                              onChange={(e) => handleActionChange(idx, 'confidence', e.target.value)}
                              className="px-3 py-2 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-lg text-xs w-24"
                              placeholder="Confidence"
                            />
                          </>
                        ) : (
                          <>
                            <input
                              type="text"
                              required
                              value={action.fact_name || ''}
                              onChange={(e) => handleActionChange(idx, 'fact_name', e.target.value)}
                              className="px-3 py-2 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-lg text-xs flex-1"
                              placeholder="Fact Name (e.g., has_debt)"
                            />
                            <input
                              type="text"
                              required
                              value={action.value || ''}
                              onChange={(e) => handleActionChange(idx, 'value', e.target.value)}
                              className="px-3 py-2 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-lg text-xs w-24"
                              placeholder="Fact Value (e.g., True)"
                            />
                          </>
                        )}
                        {ruleForm.actions.length > 1 && (
                          <button
                            type="button"
                            onClick={() => removeAction(idx)}
                            className="p-2 text-red-500 hover:bg-red-500/10 rounded-lg ml-auto"
                          >
                            <X className="w-4 h-4" />
                          </button>
                        )}
                      </div>
                      
                      {action.type === 'recommend' && (
                        <input
                          type="text"
                          required
                          value={action.reason}
                          onChange={(e) => handleActionChange(idx, 'reason', e.target.value)}
                          className="w-full px-3 py-2 bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-lg text-xs"
                          placeholder="Provide dynamic client reasoning trail explanations..."
                        />
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* Modal Save Controls */}
              <div className="flex items-center justify-end space-x-3 border-t border-gray-100 dark:border-slate-900/80 pt-4">
                <button
                  type="button"
                  onClick={() => setIsEditing(false)}
                  className="px-4 py-2 border border-gray-200 dark:border-slate-800 text-gray-700 dark:text-gray-300 rounded-xl font-medium"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-xl font-semibold shadow-lg shadow-brand-600/15"
                >
                  Save Rules Template
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
