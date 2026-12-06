import math
import json
import statistics

from config import (
    CONTEXT_WINDOW,
    SAFETY_BUFFER,
    MODEL_PRICING,
    MAX_REQUEST_COST
)


# ==========================================
# TOKEN ESTIMATION
# ==========================================

def estimate_tokens(text: str) -> int:

    return math.ceil(len(text) / 4)


# ==========================================
# COST CALCULATION
# ==========================================

def calculate_cost(
    input_tokens: int,
    output_tokens: int
) -> float:

    input_cost = (
        input_tokens / 1_000_000
    ) * MODEL_PRICING["input"]

    output_cost = (
        output_tokens / 1_000_000
    ) * MODEL_PRICING["output"]

    return input_cost + output_cost


# ==========================================
# PREFLIGHT VALIDATION
# ==========================================

def check_request(
    instructions: str,
    transcript: str,
    schema: dict,
    max_output: int
) -> dict:

    schema_text = json.dumps(schema)

    input_tokens = (
        estimate_tokens(instructions)
        + estimate_tokens(transcript)
        + estimate_tokens(schema_text)
    )

    available_input = (
        CONTEXT_WINDOW
        - max_output
        - SAFETY_BUFFER
    )

    estimated_cost = calculate_cost(
        input_tokens + SAFETY_BUFFER,
        max_output
    )

    return {
        "fits": (
            available_input > 0
            and input_tokens <= available_input
        ),

        "input_tokens": input_tokens,

        "output_budget": max_output,

        "available_input": available_input,

        "remaining": available_input - input_tokens,

        "utilization": (
            round(input_tokens / available_input * 100, 2)
            if available_input > 0
            else None
        ),

        "estimated_cost": estimated_cost,

        "within_budget": (
            estimated_cost <= MAX_REQUEST_COST
        )
    }


# ==========================================
# RESPONSE PERFORMANCE
# ==========================================

def calculate_effective_tps(
    output_tokens: int | None,
    latency: float
) -> float | None:

    if output_tokens is None or latency <= 0:
        return None

    return round(output_tokens / latency, 2)


# ==========================================
# AGGREGATED PERFORMANCE STATISTICS
# ==========================================

def calculate_performance(results: list[dict]) -> dict:

    attempted = [
        result for result in results
        if result.get("api_attempted")
    ]

    successful = [
        result for result in attempted
        if result.get("success")
    ]

    latencies = [
        result["latency"]
        for result in successful
        if result.get("latency") is not None
    ]

    known_costs = [
        result["actual_cost_estimate"]
        for result in attempted
        if result.get("actual_cost_estimate") is not None
    ]

    total_tokens = sum(
        result["total_tokens"]
        for result in attempted
        if result.get("total_tokens") is not None
    )

    return {
        "total_submissions": len(results),

        "api_operations": len(attempted),

        "successful": len(successful),

        "failed": len(attempted) - len(successful),

        "rejected": len(results) - len(attempted),

        "total_tokens": total_tokens,

        "total_estimated_cost": sum(known_costs),

        "unknown_cost_operations": (
            len(attempted) - len(known_costs)
        ),

        "success_rate": (
            round(len(successful) / len(attempted) * 100, 2)
            if attempted
            else None
        ),

        "mean_latency": (
            round(statistics.mean(latencies), 2)
            if latencies
            else None
        ),

        "median_latency": (
            round(statistics.median(latencies), 2)
            if latencies
            else None
        ),

        "min_latency": (
            min(latencies)
            if latencies
            else None
        ),

        "max_latency": (
            max(latencies)
            if latencies
            else None
        )
    }
