#!/bin/bash

# Test script for AI Gateway Router API
# Run this script after starting the backend to test all endpoints

API_URL="${API_URL:-http://localhost:8000/api/v1}"

echo "🧪 Testing AI Gateway Router API"
echo "=================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test 1: Health Check
echo -e "${YELLOW}Test 1: Health Check${NC}"
response=$(curl -s -w "\n%{http_code}" "$API_URL/health")
http_code=$(echo "$response" | tail -n 1)
body=$(echo "$response" | head -n -1)

if [ "$http_code" = "200" ]; then
    echo -e "${GREEN}✓ Health check passed${NC}"
    echo "$body" | jq .
else
    echo -e "${RED}✗ Health check failed (HTTP $http_code)${NC}"
fi
echo ""

# Test 2: Simple Query (should route to Llama 8B)
echo -e "${YELLOW}Test 2: Simple Query (should route to Llama 8B)${NC}"
response=$(curl -s -X POST "$API_URL/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is 2+2?"}')

model=$(echo "$response" | jq -r '.model_used')
cost=$(echo "$response" | jq -r '.cost_details.total_cost')

if [[ "$model" == *"8b"* ]]; then
    echo -e "${GREEN}✓ Correctly routed to Llama 8B${NC}"
    echo "Model: $model"
    echo "Cost: \$$cost"
else
    echo -e "${RED}✗ Expected Llama 8B, got $model${NC}"
fi
echo ""

# Test 3: Medium Complexity Query (should route to Llama 70B)
echo -e "${YELLOW}Test 3: Medium Complexity Query (should route to Llama 70B)${NC}"
response=$(curl -s -X POST "$API_URL/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "Explain the concept of recursion in programming with an example."}')

model=$(echo "$response" | jq -r '.model_used')
cost=$(echo "$response" | jq -r '.cost_details.total_cost')

if [[ "$model" == *"70b"* ]]; then
    echo -e "${GREEN}✓ Correctly routed to Llama 70B${NC}"
    echo "Model: $model"
    echo "Cost: \$$cost"
else
    echo -e "${YELLOW}⚠ Expected Llama 70B, got $model${NC}"
fi
echo ""

# Test 4: Complex Query (should route to Mixtral)
echo -e "${YELLOW}Test 4: Complex Query (should route to Mixtral)${NC}"
response=$(curl -s -X POST "$API_URL/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "Provide a detailed mathematical explanation of quantum entanglement, including the EPR paradox, Bell inequalities, and their implications for quantum computing. Include relevant equations and proofs."}')

model=$(echo "$response" | jq -r '.model_used')
cost=$(echo "$response" | jq -r '.cost_details.total_cost')

if [[ "$model" == *"mixtral"* ]]; then
    echo -e "${GREEN}✓ Correctly routed to Mixtral${NC}"
    echo "Model: $model"
    echo "Cost: \$$cost"
else
    echo -e "${YELLOW}⚠ Expected Mixtral, got $model${NC}"
fi
echo ""

# Test 5: Analyze Endpoint
echo -e "${YELLOW}Test 5: Analyze Endpoint${NC}"
response=$(curl -s -X POST "$API_URL/analyze" \
  -H "Content-Type: application/json" \
  -d '{"query": "Hello, how are you?"}')

recommended_model=$(echo "$response" | jq -r '.recommended_model')
complexity=$(echo "$response" | jq -r '.analysis.overall_complexity')

echo "Recommended Model: $recommended_model"
echo "Complexity Score: $complexity"
echo -e "${GREEN}✓ Analysis completed${NC}"
echo ""

# Test 6: Analytics Endpoint
echo -e "${YELLOW}Test 6: Analytics Endpoint${NC}"
response=$(curl -s "$API_URL/analytics")

total_queries=$(echo "$response" | jq -r '.summary.total_queries')
savings=$(echo "$response" | jq -r '.summary.savings_percentage')

echo "Total Queries: $total_queries"
echo "Savings: ${savings}%"
echo -e "${GREEN}✓ Analytics retrieved${NC}"
echo ""

echo -e "${GREEN}=================================="
echo "All tests completed!"
echo "==================================${NC}"
