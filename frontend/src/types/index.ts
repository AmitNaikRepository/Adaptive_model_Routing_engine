export interface Analytics {
  date_range: {
    start: string;
    end: string;
  };
  summary: {
    total_queries: number;
    total_cost: number;
    estimated_premium_cost: number;
    total_savings: number;
    savings_percentage: number;
  };
  model_distribution: {
    mixtral: ModelStats;
    llama_70b: ModelStats;
    llama_8b: ModelStats;
  };
  daily_data: DailyData[];
}

export interface ModelStats {
  queries: number;
  cost: number;
  percentage: number;
}

export interface DailyData {
  date: string;
  total_cost: number;
  estimated_premium_cost: number;
  savings: number;
  queries: number;
}

export interface QueryRequest {
  query: string;
  force_model?: string;
}

export interface QueryResponse {
  response: string;
  model_used: string;
  routing_details: {
    complexity_score: number;
    token_count: number;
    is_sensitive: boolean;
    sensitivity_type: string;
    routing_reason: string;
    fallback_used: boolean;
  };
  cost_details: {
    input_tokens: number;
    output_tokens: number;
    total_tokens: number;
    input_cost: number;
    output_cost: number;
    total_cost: number;
  };
  performance: {
    response_time: number;
  };
  cache_hit: boolean;
}

export interface SummaryStats {
  total_queries: number;
  total_cost: string;
  estimated_premium_cost: string;
  total_savings: string;
  savings_percentage: string;
  model_usage: {
    llama_8b: string;
    llama_70b: string;
    mixtral: string;
  };
}
