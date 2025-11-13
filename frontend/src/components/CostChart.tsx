import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import type { DailyData } from '../types';

interface CostChartProps {
  data: DailyData[];
}

export default function CostChart({ data }: CostChartProps) {
  return (
    <div className="bg-slate-800/50 rounded-xl p-6 border border-slate-700">
      <h2 className="text-xl font-semibold text-white mb-4">Cost Comparison Over Time</h2>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
          <XAxis
            dataKey="date"
            stroke="#9CA3AF"
            tick={{ fill: '#9CA3AF' }}
          />
          <YAxis
            stroke="#9CA3AF"
            tick={{ fill: '#9CA3AF' }}
            tickFormatter={(value) => `$${value.toFixed(2)}`}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: '#1e293b',
              border: '1px solid #475569',
              borderRadius: '0.5rem',
              color: '#fff',
            }}
            formatter={(value: number) => [`$${value.toFixed(4)}`, '']}
          />
          <Legend
            wrapperStyle={{ color: '#9CA3AF' }}
          />
          <Line
            type="monotone"
            dataKey="estimated_premium_cost"
            stroke="#a855f7"
            strokeWidth={2}
            name="Premium Model Cost"
            dot={{ fill: '#a855f7' }}
          />
          <Line
            type="monotone"
            dataKey="total_cost"
            stroke="#10b981"
            strokeWidth={2}
            name="Actual Cost"
            dot={{ fill: '#10b981' }}
          />
          <Line
            type="monotone"
            dataKey="savings"
            stroke="#eab308"
            strokeWidth={2}
            name="Savings"
            dot={{ fill: '#eab308' }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
