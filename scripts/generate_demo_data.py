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
    Target: 65% Haiku, 25% Sonnet, 10% GPT-4
    """
    total = 10000
    haiku_pct = 0.65
    sonnet_pct = 0.25
    gpt4_pct = 0.10

    return (
        int(total * haiku_pct),  # 6500
        int(total * sonnet_pct),  # 2500
        int(total * gpt4_pct),     # 1000
    )


def calculate_costs(haiku_count: int, sonnet_count: int, gpt4_count: int) -> dict:
    """Calculate expected costs based on query distribution."""
    # Average tokens per query
    avg_input_tokens = 100
    avg_output_tokens = 200

    # Cost per 1K tokens
    haiku_input_cost = 0.00025
    haiku_output_cost = 0.00125
    sonnet_input_cost = 0.003
    sonnet_output_cost = 0.015
    gpt4_input_cost = 0.03
    gpt4_output_cost = 0.06

    # Calculate costs
    haiku_cost = haiku_count * (
        (avg_input_tokens / 1000) * haiku_input_cost +
        (avg_output_tokens / 1000) * haiku_output_cost
    )

    sonnet_cost = sonnet_count * (
        (avg_input_tokens / 1000) * sonnet_input_cost +
        (avg_output_tokens / 1000) * sonnet_output_cost
    )

    gpt4_cost = gpt4_count * (
        (avg_input_tokens / 1000) * gpt4_input_cost +
        (avg_output_tokens / 1000) * gpt4_output_cost
    )

    actual_cost = haiku_cost + sonnet_cost + gpt4_cost

    # Calculate GPT-4 only cost
    total_queries = haiku_count + sonnet_count + gpt4_count
    gpt4_only_cost = total_queries * (
        (avg_input_tokens / 1000) * gpt4_input_cost +
        (avg_output_tokens / 1000) * gpt4_output_cost
    )

    savings = gpt4_only_cost - actual_cost
    savings_pct = (savings / gpt4_only_cost) * 100

    return {
        "haiku_cost": haiku_cost,
        "sonnet_cost": sonnet_cost,
        "gpt4_cost": gpt4_cost,
        "actual_cost": actual_cost,
        "gpt4_only_cost": gpt4_only_cost,
        "savings": savings,
        "savings_percentage": savings_pct,
    }


def print_demo_results():
    """Print expected demo results."""
    haiku_count, sonnet_count, gpt4_count = calculate_expected_distribution()
    costs = calculate_costs(haiku_count, sonnet_count, gpt4_count)

    print("=" * 60)
    print("AI Gateway Router - Expected Demo Results")
    print("=" * 60)
    print()
    print(f"Total Queries: {haiku_count + sonnet_count + gpt4_count:,}")
    print(f"Actual Cost: ${costs['actual_cost']:.2f}")
    print(f"GPT-4 Only Cost: ${costs['gpt4_only_cost']:.2f}")
    print(f"Total Savings: ${costs['savings']:.2f}")
    print(f"Savings Percentage: {costs['savings_percentage']:.1f}%")
    print()
    print("Model Distribution:")
    print(f"├─ Claude Haiku: {(haiku_count/10000)*100:.0f}% ({haiku_count:,} queries) - ${costs['haiku_cost']:.2f}")
    print(f"├─ Claude Sonnet: {(sonnet_count/10000)*100:.0f}% ({sonnet_count:,} queries) - ${costs['sonnet_cost']:.2f}")
    print(f"└─ GPT-4: {(gpt4_count/10000)*100:.0f}% ({gpt4_count:,} queries) - ${costs['gpt4_cost']:.2f}")
    print()
    print("=" * 60)
    print()
    print("Sample Queries:")
    print()
    print("Simple (Haiku):")
    for q in SIMPLE_QUERIES[:3]:
        print(f"  - {q}")
    print()
    print("Medium (Sonnet):")
    for q in MEDIUM_QUERIES[:3]:
        print(f"  - {q}")
    print()
    print("Complex (GPT-4):")
    for q in COMPLEX_QUERIES[:2]:
        print(f"  - {q}")
    print()
    print("Sensitive (GPT-4):")
    for q in SENSITIVE_QUERIES[:2]:
        print(f"  - {q}")
    print()
    print("=" * 60)


if __name__ == "__main__":
    print_demo_results()
