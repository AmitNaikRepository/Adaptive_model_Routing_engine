import { useState, useEffect } from 'react';
import { TrendingDown, DollarSign, Activity, Zap } from 'lucide-react';
import { apiService } from '../services/api';
import type { Analytics, SummaryStats } from '../types';
import CostChart from './CostChart';
import ModelDistribution from './ModelDistribution';
import QueryTester from './QueryTester';

export default function Dashboard() {
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [summary, setSummary] = useState<SummaryStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [analyticsData, summaryData] = await Promise.all([
        apiService.getAnalytics(),
        apiService.getSummaryStats(),
      ]);
      setAnalytics(analyticsData);
      setSummary(summaryData);
    } catch (err) {
      setError('Failed to load analytics data');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <Activity className="w-12 h-12 mx-auto mb-4 animate-spin text-blue-500" />
          <p className="text-gray-400">Loading analytics...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <p className="text-red-500 mb-4">{error}</p>
          <button
            onClick={loadData}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      {/* Header */}
      <header className="bg-slate-800/50 border-b border-slate-700 backdrop-blur">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-white flex items-center gap-3">
                <Zap className="text-yellow-400" />
                AI Gateway Router
              </h1>
              <p className="text-gray-400 mt-1">
                Intelligent model routing with cost optimization
              </p>
            </div>
            <button
              onClick={loadData}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
            >
              Refresh
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Cards */}
        {summary && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <StatCard
              title="Total Queries"
              value={summary.total_queries.toLocaleString()}
              icon={<Activity className="w-6 h-6" />}
              color="blue"
            />
            <StatCard
              title="Total Cost"
              value={summary.total_cost}
              icon={<DollarSign className="w-6 h-6" />}
              color="green"
            />
            <StatCard
              title="Total Savings"
              value={summary.total_savings}
              icon={<TrendingDown className="w-6 h-6" />}
              color="purple"
            />
            <StatCard
              title="Savings Rate"
              value={summary.savings_percentage}
              icon={<Zap className="w-6 h-6" />}
              color="yellow"
              highlight
            />
          </div>
        )}

        {/* Query Tester */}
        <div className="mb-8">
          <QueryTester onQueryComplete={loadData} />
        </div>

        {/* Charts */}
        {analytics && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            <CostChart data={analytics.daily_data} />
            <ModelDistribution distribution={analytics.model_distribution} />
          </div>
        )}

        {/* Model Usage Details */}
        {summary && (
          <div className="bg-slate-800/50 rounded-xl p-6 border border-slate-700">
            <h2 className="text-xl font-semibold text-white mb-4">
              Model Usage Distribution
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <ModelUsageCard
                model="Llama 8B"
                percentage={summary.model_usage.llama_8b}
                color="bg-green-500"
                description="Fast & economical"
              />
              <ModelUsageCard
                model="Llama 70B"
                percentage={summary.model_usage.llama_70b}
                color="bg-blue-500"
                description="Balanced performance"
              />
              <ModelUsageCard
                model="Mixtral 8x7B"
                percentage={summary.model_usage.mixtral}
                color="bg-purple-500"
                description="Premium quality"
              />
            </div>          </div>
        )}
      </main>
    </div>
  );
}

interface StatCardProps {
  title: string;
  value: string | number;
  icon: React.ReactNode;
  color: 'blue' | 'green' | 'purple' | 'yellow';
  highlight?: boolean;
}

function StatCard({ title, value, icon, color, highlight }: StatCardProps) {
  const colorClasses = {
    blue: 'bg-blue-500/20 text-blue-400 border-blue-500/50',
    green: 'bg-green-500/20 text-green-400 border-green-500/50',
    purple: 'bg-purple-500/20 text-purple-400 border-purple-500/50',
    yellow: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/50',
  };

  return (
    <div
      className={`bg-slate-800/50 rounded-xl p-6 border ${
        highlight ? 'border-yellow-500/50 ring-2 ring-yellow-500/20' : 'border-slate-700'
      }`}
    >
      <div className="flex items-center justify-between mb-2">
        <span className="text-gray-400 text-sm font-medium">{title}</span>
        <div className={`p-2 rounded-lg ${colorClasses[color]}`}>{icon}</div>
      </div>
      <p className="text-3xl font-bold text-white">{value}</p>
    </div>
  );
}

interface ModelUsageCardProps {
  model: string;
  percentage: string;
  color: string;
  description: string;
}

function ModelUsageCard({ model, percentage, color, description }: ModelUsageCardProps) {
  return (
    <div className="bg-slate-900/50 rounded-lg p-4 border border-slate-700">
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-white font-medium">{model}</h3>
        <span className={`px-2 py-1 rounded text-sm font-bold text-white ${color}`}>
          {percentage}
        </span>
      </div>
      <p className="text-gray-400 text-sm">{description}</p>
      <div className="mt-3 bg-slate-700 rounded-full h-2 overflow-hidden">
        <div
          className={`h-full ${color} transition-all duration-500`}
          style={{ width: percentage }}
        />
      </div>
    </div>
  );
}
