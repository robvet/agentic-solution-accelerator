"""
Test Data Generator for Evaluations

Runs your agent against test queries and captures query/response/context
for evaluation by azure-ai-evaluation SDK.

USAGE:
    cd src
    python -m evaluations.generate_test_data
    
    # Or with custom output path:
    python -m evaluations.generate_test_data --output ./my_test_data.jsonl

OUTPUT FORMAT (JSONL):
    {"query": "...", "response": "...", "context": "...", "routed_to": "..."}

The output file can be fed directly to the evaluation runner.
"""
import json
import argparse
import requests
from pathlib import Path
from datetime import datetime


# Test queries covering all tool categories
TEST_QUERIES = [
    # Knowledge Base queries
    {"query": "What is the return policy for online orders?", "category": "knowledge_base"},
    {"query": "How long does shipping take?", "category": "knowledge_base"},
    {"query": "How do I reset my account password?", "category": "knowledge_base"},
    
    # Record Lookup queries
    {"query": "What is the status of order ORD-10045?", "category": "record_lookup"},
    {"query": "Look up support case CASE-2001", "category": "record_lookup"},
    
    # Action queries
    {"query": "Cancel order ORD-10046", "category": "action"},
    {"query": "Escalate case CASE-2002 to a manager", "category": "action"},
]


def call_agent(query: str, api_url: str = "http://localhost:8000") -> dict:
    """
    Call the agent API and return response with metadata.
    
    Args:
        query: User query to send to agent
        api_url: Base URL of FastAPI backend
        
    Returns:
        Dict with response and routing metadata
    """
    try:
        response = requests.post(
            f"{api_url}/chat",
            json={"message": query, "customer_name": "Test User"},
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
        
        return {
            "success": True,
            "response": data.get("answer", ""),
            "routed_to": data.get("routed_to", "unknown"),
            "confidence": data.get("confidence", 0.0),
            "rewritten_input": data.get("rewritten_input", query),
        }
    except Exception as e:
        return {
            "success": False,
            "response": f"Error: {e}",
            "routed_to": "error",
            "confidence": 0.0,
            "rewritten_input": query,
        }


def generate_test_data(
    output_path: Path,
    api_url: str = "http://localhost:8000",
    queries: list[dict] | None = None
) -> None:
    """
    Generate test data JSONL file by running queries through the agent.
    
    Args:
        output_path: Path to output JSONL file
        api_url: Base URL of FastAPI backend
        queries: List of query dicts (uses TEST_QUERIES if None)
    """
    queries = queries or TEST_QUERIES
    results = []
    
    print(f"Generating test data from {len(queries)} queries...")
    print(f"API URL: {api_url}")
    print("-" * 60)
    
    for i, item in enumerate(queries, 1):
        query = item["query"]
        expected_category = item["category"]
        
        print(f"[{i}/{len(queries)}] {query[:50]}...", end=" ", flush=True)
        
        result = call_agent(query, api_url)
        
        if result["success"]:
            print(f"[OK] -> {result['routed_to']}")
        else:
            print(f"[FAIL] Error")
        
        # Format for azure-ai-evaluation
        eval_record = {
            "query": query,
            "response": result["response"],
            "context": f"Category: {expected_category}. Customer: Test User.",
            # Metadata for analysis (no timestamp - causes pandas serialization issues)
            "routed_to": result["routed_to"],
            "expected_category": expected_category,
            "confidence": result["confidence"],
        }
        results.append(eval_record)
    
    # Write JSONL
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        for record in results:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    
    print("-" * 60)
    print(f"[OK] Generated {len(results)} records -> {output_path}")
    
    # Summary stats
    successful = sum(1 for r in results if r["routed_to"] != "error")
    correct_routing = sum(1 for r in results if r["routed_to"] == r["expected_category"])
    print(f"  Successful: {successful}/{len(results)}")
    print(f"  Correct routing: {correct_routing}/{len(results)}")


def main():
    parser = argparse.ArgumentParser(description="Generate test data for evaluations")
    parser.add_argument(
        "--output", "-o",
        type=Path,
        default=Path("evaluations/data/test_data.jsonl"),
        help="Output JSONL file path"
    )
    parser.add_argument(
        "--api-url",
        type=str,
        default="http://localhost:8000",
        help="FastAPI backend URL"
    )
    
    args = parser.parse_args()
    
    generate_test_data(args.output, args.api_url)


if __name__ == "__main__":
    main()
