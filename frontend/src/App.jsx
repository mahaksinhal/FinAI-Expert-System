import React, { useState, useEffect } from 'react';
import { api } from './utils/api';
import AuthPages from './components/AuthPages';
import ProfilerForm from './components/ProfilerForm';
import Dashboard from './components/Dashboard';
import ExplanationPanel from './components/ExplanationPanel';
import AdminDashboard from './components/AdminDashboard';
import { Compass, Briefcase, Award, Shield, KeyRound, LogOut, Sun, Moon, Sparkles } from 'lucide-react';

export default function App() {
  const [token, setToken] = useState(localStorage.getItem('token') || '');
  const [user, setUser] = useState(null);
  
  const [profile, setProfile] = useState(null);
  const [recommendation, setRecommendation] = useState(null);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [theme, setTheme] = useState(localStorage.getItem('theme') || 'dark');
  
  const [loading, setLoading] = useState(true);

  // Initialize and validate token
  useEffect(() => {
    const initSession = async () => {
      if (token) {
        try {
          const userDetails = await api.getMe();
          setUser(userDetails);
          localStorage.setItem('user', JSON.stringify(userDetails));
          
          // Try loading financial profile
          try {
            const userProfile = await api.getProfile();
            setProfile(userProfile);
            
            // Try loading history / generate
            const history = await api.getHistory();
            if (history && history.length > 0) {
              setRecommendation(history[0]);
            } else {
              // Generate initial recommendation if profile is ready
              const newRec = await api.generateRecommendations();
              setRecommendation(newRec);
            }
          } catch (profileErr) {
            // Profile might not be completed yet, redirect to profiler
            setActiveTab('profiler');
          }
        } catch (err) {
          // Token expired or invalid
          handleLogout();
        }
      }
      setLoading(false);
    };

    initSession();
  }, [token]);

  // Apply dark/light theme class
  useEffect(() => {
    const root = window.document.documentElement;
    if (theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
    localStorage.setItem('theme', theme);
  }, [theme]);

  const handleAuthSuccess = (authenticatedUser) => {
    setToken(localStorage.getItem('token') || '');
    setUser(authenticatedUser);
    setActiveTab('dashboard');
  };

  const handleLogout = () => {
    api.logout();
    setToken('');
    setUser(null);
    setProfile(null);
    setRecommendation(null);
    setActiveTab('dashboard');
  };

  const handleProfileSaveSuccess = async (savedProfile) => {
    setProfile(savedProfile);
    try {
      // Trigger rules engine analysis instantly on profile updates
      const newRec = await api.generateRecommendations();
      setRecommendation(newRec);
      setActiveTab('dashboard');
    } catch (err) {
      console.error("Rules inference triggering failure: ", err);
      setActiveTab('dashboard');
    }
  };

  const toggleTheme = () => {
    setTheme(prev => prev === 'dark' ? 'light' : 'dark');
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-55 dark:bg-slate-950 transition-colors duration-300">
        <div className="flex flex-col items-center space-y-4">
          <div className="w-12 h-12 border-4 border-brand-500 border-t-transparent rounded-full animate-spin"></div>
          <p className="text-gray-400 dark:text-gray-500 font-semibold text-sm">Initializing wealth portal...</p>
        </div>
      </div>
    );
  }

  // Not authenticated
  if (!token || !user) {
    return <AuthPages onAuthSuccess={handleAuthSuccess} />;
  }

  return (
    <div className="min-h-screen flex bg-gray-50 text-gray-900 dark:bg-slate-950 dark:text-gray-100 transition-colors duration-300">
      {/* Sidebar Navigation */}
      <aside className="w-64 bg-white dark:bg-slate-900 border-r border-gray-100 dark:border-slate-850 flex flex-col justify-between flex-shrink-0 z-10 transition-colors duration-300">
        <div className="p-6">
          {/* Logo brand */}
          <div className="flex items-center space-x-3 mb-8">
            <div className="w-9 h-9 bg-brand-600 rounded-lg flex items-center justify-center shadow shadow-brand-500/20">
              <Award className="text-white w-5 h-5" />
            </div>
            <span className="font-extrabold tracking-tight text-lg text-gray-900 dark:text-white">
              FinAI <span className="text-brand-500 font-medium">Advisory</span>
            </span>
          </div>

          {/* Navigation Links */}
          <nav className="space-y-1.5">
            <button
              onClick={() => setActiveTab('dashboard')}
              className={`w-full flex items-center space-x-3 px-4 py-3 rounded-xl text-sm font-semibold transition-all ${
                activeTab === 'dashboard'
                  ? 'bg-brand-500/10 text-brand-700 dark:text-brand-400 font-bold'
                  : 'text-gray-500 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-slate-800/40'
              }`}
            >
              <Briefcase className="w-5 h-5" />
              <span>Dashboard</span>
            </button>

            <button
              onClick={() => setActiveTab('profiler')}
              className={`w-full flex items-center space-x-3 px-4 py-3 rounded-xl text-sm font-semibold transition-all ${
                activeTab === 'profiler'
                  ? 'bg-brand-500/10 text-brand-700 dark:text-brand-400 font-bold'
                  : 'text-gray-500 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-slate-800/40'
              }`}
            >
              <Sparkles className="w-5 h-5" />
              <span>Financial Profiler</span>
            </button>

            {recommendation && (
              <button
                onClick={() => setActiveTab('explanation')}
                className={`w-full flex items-center space-x-3 px-4 py-3 rounded-xl text-sm font-semibold transition-all ${
                  activeTab === 'explanation'
                    ? 'bg-brand-500/10 text-brand-700 dark:text-brand-400 font-bold'
                    : 'text-gray-500 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-slate-800/40'
                }`}
              >
                <Compass className="w-5 h-5" />
                <span>AI Explanations</span>
              </button>
            )}

            {/* Admin Visible Panel Only */}
            {user.is_admin && (
              <button
                onClick={() => setActiveTab('admin')}
                className={`w-full flex items-center space-x-3 px-4 py-3 rounded-xl text-sm font-semibold border border-transparent transition-all ${
                  activeTab === 'admin'
                    ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-700 dark:text-emerald-400 font-bold'
                    : 'text-gray-500 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-slate-800/40'
                }`}
              >
                <Shield className="w-5 h-5" />
                <span>Admin Console</span>
              </button>
            )}
          </nav>
        </div>

        {/* Sidebar Footer */}
        <div className="p-6 border-t border-gray-100 dark:border-slate-850 space-y-4">
          {/* Theme & User Profile Details */}
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-9 h-9 rounded-full bg-brand-500/10 text-brand-600 dark:text-brand-400 flex items-center justify-center font-bold text-sm">
                {user.email[0].toUpperCase()}
              </div>
              <div className="overflow-hidden">
                <span className="block text-xs font-semibold text-gray-900 dark:text-white truncate max-w-[120px]">{user.email}</span>
                <span className="block text-[10px] text-gray-400 uppercase tracking-wider">{user.is_admin ? 'Admin' : 'Client'}</span>
              </div>
            </div>
            
            <button
              onClick={toggleTheme}
              className="p-2 bg-gray-50 dark:bg-slate-850 border border-gray-200 dark:border-slate-850 text-gray-500 dark:text-gray-400 hover:text-gray-800 dark:hover:text-white rounded-xl transition-all"
            >
              {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </button>
          </div>

          <button
            onClick={handleLogout}
            className="w-full py-2.5 bg-gray-50 hover:bg-gray-100 dark:bg-slate-850 dark:hover:bg-slate-800 text-gray-600 dark:text-gray-400 font-semibold rounded-xl flex items-center justify-center space-x-2 text-xs transition-all border border-gray-200 dark:border-slate-850"
          >
            <LogOut className="w-4 h-4" />
            <span>Sign Out</span>
          </button>
        </div>
      </aside>

      {/* Main Workspace Frame */}
      <main className="flex-1 overflow-y-auto p-8 relative">
        {/* Background ambient lighting */}
        <div className="absolute top-0 right-0 w-96 h-96 bg-brand-500/5 dark:bg-brand-500/5 rounded-full filter blur-3xl -z-10 pointer-events-none"></div>
        
        {activeTab === 'dashboard' && (
          <Dashboard
            profile={profile}
            recommendation={recommendation}
            onReAnalyze={() => setActiveTab('profiler')}
            onShowExplanation={() => setActiveTab('explanation')}
          />
        )}

        {activeTab === 'profiler' && (
          <ProfilerForm
            initialProfile={profile}
            onSaveSuccess={handleProfileSaveSuccess}
          />
        )}

        {activeTab === 'explanation' && (
          <ExplanationPanel
            recommendation={recommendation}
            onBack={() => setActiveTab('dashboard')}
          />
        )}

        {activeTab === 'admin' && user.is_admin && (
          <AdminDashboard />
        )}
      </main>
    </div>
  );
}
