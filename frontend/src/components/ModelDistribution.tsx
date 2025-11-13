import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import type { Analytics } from '../types';

interface ModelDistributionProps {
  distribution: Analytics['model_distribution'];
}

const COLORS = {
  llama_8b: '#10b981',
  llama_70b: '#3b82f6',
  mixtral: '#a855f7',
};

export default function ModelDistribution({ distribution }: ModelDistributionProps) {
  const data = [
    { name: 'Llama 8B', value: distribution.llama_8b.queries, cost: distribution.llama_8b.cost },
    { name: 'Llama 70B', value: distribution.llama_70b.queries, cost: distribution.llama_70b.cost },
    { name: 'Mixtral 8x7B', value: distribution.mixtral.queries, cost: distribution.mixtral.cost },
  ].filter(item => item.value > 0);

  return (
    <div className="bg-slate-800/50 rounded-xl p-6 border border-slate-700">
      <h2 className="text-xl font-semibold text-white mb-4">Query Distribution by Model</h2>
      <ResponsiveContainer width="100%" height={300}>
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            labelLine={false}
            label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(1)}%`}
            outerRadius={80}
            fill="#8884d8"
            dataKey="value"
          >
            {data.map((entry, index) => (
              <Cell
                key={`cell-${index}`}
                fill={
                  entry.name.includes('8B')
                    ? COLORS.llama_8b
                    : entry.name.includes('70B')
                    ? COLORS.llama_70b
                    : COLORS.mixtral
                }
              />
            ))}
          </Pie>
          <Tooltip
            contentStyle={{
              backgroundColor: '#1e293b',
              border: '1px solid #475569',
              borderRadius: '0.5rem',
              color: '#fff',
            }}
            formatter={(value: number, name: string, props: any) => [
              `${value} queries ($${props.payload.cost.toFixed(4)})`,
              name,
            ]}
          />
          <Legend
            wrapperStyle={{ color: '#9CA3AF' }}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
