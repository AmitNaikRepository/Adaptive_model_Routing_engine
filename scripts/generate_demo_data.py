#!/usr/bin/env python3
"""
Generate demo data for the AI Gateway Router.
Simulates queries to demonstrate 60-70% cost savings.
"""

import asyncio
import random
from datetime import datetime, timedelta
from typing import List, Tuple

# Sample queries categorized by complexity
SIMPLE_QUERIES = [
    "What is 2+2?",
    "What's the capital of France?",
    "Hello, how are you?",
    "What day is it?",
    "Define 'apple'",
    "What color is the sky?",
    "How many days in a week?",
    "What is the opposite of hot?",
    "Name a fruit",
    "What language is spoken in Spain?",
]

MEDIUM_QUERIES = [
    "Explain the concept of recursion in programming",
    "What are the benefits of exercise?",
    "How does photosynthesis work?",
    "Explain the water cycle",
    "What is machine learning?",
    "Describe the solar system",
    "How do vaccines work?",
    "What is climate change?",
    "Explain supply and demand",
    "What is the internet?",
]

COMPLEX_QUERIES = [
    "Provide a detailed mathematical explanation of quantum entanglement",
    "Analyze the economic implications of central bank digital currencies",
    "Explain the proof of Fermat's Last Theorem",
    "Design a distributed consensus algorithm for blockchain",
    "Analyze the philosophical implications of Gödel's incompleteness theorems",
    "Develop a comprehensive strategy for combating antibiotic resistance",
    "Explain the mathematical foundations of neural networks",
    "Analyze the geopolitical implications of renewable energy",
]

SENSITIVE_QUERIES = [
    "Analyze this medical report: Patient shows elevated blood pressure of 180/120",
    "Review this legal contract for potential issues",
    "Evaluate this financial investment strategy",
    "Assess this patient's symptoms for diagnosis",
]


def calculate_expected_distribution() -> Tuple[int, int, int]:
    """
    Calculate expected distribution for 10,000 queries.
    Target: 65% Llama 8B, 25% Llama 70B, 10% Mixtral
    """
    total = 10000
    llama_8b_pct = 0.65
    llama_70b_pct = 0.25
    mixtral_pct = 0.10

    return (
        int(total * llama_8b_pct),  # 6500
        int(total * llama_70b_pct),  # 2500
        int(total * mixtral_pct),     # 1000
    )


def calculate_costs(llama_8b_count: int, llama_70b_count: int, mixtral_count: int) -> dict:
    """Calculate expected costs based on query distribution."""
    # Average tokens per query
    avg_input_tokens = 100
    avg_output_tokens = 200

    # Groq cost per 1K tokens
    llama_8b_input_cost = 0.00005
    llama_8b_output_cost = 0.00008
    llama_70b_input_cost = 0.00059
    llama_70b_output_cost = 0.00079
    mixtral_input_cost = 0.00024
    mixtral_output_cost = 0.00024

    # Premium baseline cost per 1K tokens (for comparison)
    premium_input_cost = 0.03
    premium_output_cost = 0.06

    # Calculate costs for each model
    llama_8b_cost = llama_8b_count * (
        (avg_input_tokens / 1000) * llama_8b_input_cost +
        (avg_output_tokens / 1000) * llama_8b_output_cost
    )

    llama_70b_cost = llama_70b_count * (
        (avg_input_tokens / 1000) * llama_70b_input_cost +
        (avg_output_tokens / 1000) * llama_70b_output_cost
    )

    mixtral_cost = mixtral_count * (
        (avg_input_tokens / 1000) * mixtral_input_cost +
        (avg_output_tokens / 1000) * mixtral_output_cost
    )

    actual_cost = llama_8b_cost + llama_70b_cost + mixtral_cost

    # Calculate premium model only cost (baseline comparison)
    total_queries = llama_8b_count + llama_70b_count + mixtral_count
    premium_only_cost = total_queries * (
        (avg_input_tokens / 1000) * premium_input_cost +
        (avg_output_tokens / 1000) * premium_output_cost
    )

    savings = premium_only_cost - actual_cost
    savings_pct = (savings / premium_only_cost) * 100

    return {
        "llama_8b_cost": llama_8b_cost,
        "llama_70b_cost": llama_70b_cost,
        "mixtral_cost": mixtral_cost,
        "actual_cost": actual_cost,
        "premium_only_cost": premium_only_cost,
        "savings": savings,
        "savings_percentage": savings_pct,
    }


def print_demo_results():
    """Print expected demo results."""
    llama_8b_count, llama_70b_count, mixtral_count = calculate_expected_distribution()
    costs = calculate_costs(llama_8b_count, llama_70b_count, mixtral_count)

    print("=" * 60)
    print("AI Gateway Router - Expected Demo Results")
    print("=" * 60)
    print()
    print(f"Total Queries: {llama_8b_count + llama_70b_count + mixtral_count:,}")
    print(f"Actual Cost (Groq): ${costs['actual_cost']:.2f}")
    print(f"Premium Model Cost: ${costs['premium_only_cost']:.2f}")
    print(f"Total Savings: ${costs['savings']:.2f}")
    print(f"Savings Percentage: {costs['savings_percentage']:.1f}%")
    print()
    print("Model Distribution:")
    print(f"├─ Llama 3.1 8B: {(llama_8b_count/10000)*100:.0f}% ({llama_8b_count:,} queries) - ${costs['llama_8b_cost']:.2f}")
    print(f"├─ Llama 3.1 70B: {(llama_70b_count/10000)*100:.0f}% ({llama_70b_count:,} queries) - ${costs['llama_70b_cost']:.2f}")
    print(f"└─ Mixtral 8x7B: {(mixtral_count/10000)*100:.0f}% ({mixtral_count:,} queries) - ${costs['mixtral_cost']:.2f}")
    print()
    print("=" * 60)
    print()
    print("Sample Queries:")
    print()
    print("Simple (Llama 8B):")
    for q in SIMPLE_QUERIES[:3]:
        print(f"  - {q}")
    print()
    print("Medium (Llama 70B):")
    for q in MEDIUM_QUERIES[:3]:
        print(f"  - {q}")
    print()
    print("Complex (Mixtral):")
    for q in COMPLEX_QUERIES[:2]:
        print(f"  - {q}")
    print()
    print("Sensitive (Mixtral):")
    for q in SENSITIVE_QUERIES[:2]:
        print(f"  - {q}")
    print()
    print("=" * 60)


if __name__ == "__main__":
    print_demo_results()
