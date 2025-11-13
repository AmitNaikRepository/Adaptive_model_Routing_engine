import { useState } from 'react';
import { Send, Loader2, CheckCircle, AlertCircle } from 'lucide-react';
import { apiService } from '../services/api';
import type { QueryResponse } from '../types';

interface QueryTesterProps {
  onQueryComplete?: () => void;
}

export default function QueryTester({ onQueryComplete }: QueryTesterProps) {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<QueryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    try {
      setLoading(true);
      setError(null);
      const result = await apiService.processQuery({ query });
      setResponse(result);
      onQueryComplete?.();
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to process query');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const exampleQueries = [
    "What's 2+2?",
    "Explain quantum entanglement and its implications for quantum computing",
    "Analyze this medical report: Patient shows elevated blood pressure...",
  ];

  return (
    <div className="bg-slate-800/50 rounded-xl p-6 border border-slate-700">
      <h2 className="text-xl font-semibold text-white mb-4">Test Query Router</h2>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Enter your query here..."
            rows={4}
            className="w-full px-4 py-3 bg-slate-900/50 border border-slate-700 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        <div className="flex gap-2">
          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="flex-1 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 transition"
          >
            {loading ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                Processing...
              </>
            ) : (
              <>
                <Send className="w-5 h-5" />
                Send Query
              </>
            )}
          </button>
        </div>

        <div className="flex flex-wrap gap-2">
          <span className="text-sm text-gray-400">Try:</span>
          {exampleQueries.map((example, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => setQuery(example)}
              className="px-3 py-1 text-sm bg-slate-700 text-gray-300 rounded-md hover:bg-slate-600 transition"
            >
              {example.substring(0, 30)}...
            </button>
          ))}
        </div>
      </form>

      {error && (
        <div className="mt-4 p-4 bg-red-500/20 border border-red-500/50 rounded-lg flex items-start gap-3">
          <AlertCircle className="w-5 h-5 text-red-400 flex-shrink-0 mt-0.5" />
          <div>
            <p className="text-red-400 font-medium">Error</p>
            <p className="text-red-300 text-sm mt-1">{error}</p>
          </div>
        </div>
      )}

      {response && (
        <div className="mt-6 space-y-4">
          <div className="p-4 bg-green-500/20 border border-green-500/50 rounded-lg flex items-start gap-3">
            <CheckCircle className="w-5 h-5 text-green-400 flex-shrink-0 mt-0.5" />
            <div className="flex-1">
              <p className="text-green-400 font-medium mb-2">Response</p>
              <p className="text-gray-300 text-sm whitespace-pre-wrap">{response.response}</p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="bg-slate-900/50 rounded-lg p-4 border border-slate-700">
              <h3 className="text-white font-medium mb-3">Routing Details</h3>
              <dl className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <dt className="text-gray-400">Model:</dt>
                  <dd className="text-white font-mono">{response.model_used}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-gray-400">Complexity:</dt>
                  <dd className="text-white">{(response.routing_details.complexity_score * 100).toFixed(1)}%</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-gray-400">Tokens:</dt>
                  <dd className="text-white">{response.routing_details.token_count}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-gray-400">Reason:</dt>
                  <dd className="text-white text-right">{response.routing_details.routing_reason}</dd>
                </div>
              </dl>
            </div>

            <div className="bg-slate-900/50 rounded-lg p-4 border border-slate-700">
              <h3 className="text-white font-medium mb-3">Cost Details</h3>
              <dl className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <dt className="text-gray-400">Input Tokens:</dt>
                  <dd className="text-white">{response.cost_details.input_tokens}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-gray-400">Output Tokens:</dt>
                  <dd className="text-white">{response.cost_details.output_tokens}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-gray-400">Total Cost:</dt>
                  <dd className="text-green-400 font-bold">${response.cost_details.total_cost.toFixed(6)}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-gray-400">Response Time:</dt>
                  <dd className="text-white">{response.performance.response_time.toFixed(2)}s</dd>
                </div>
              </dl>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
