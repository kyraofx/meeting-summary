import time

from datetime import date

from openai import (
    OpenAI,
    OpenAIError,
    RateLimitError,
    AuthenticationError,
    APIConnectionError
)

from pydantic import ValidationError

from prompts import build_instructions

from config import (
    API_KEY,
    BASE_URL,
    MODEL,
    REQUEST_TIMEOUT,
    MAX_RETRIES,
    TOKEN_LIMITS,
    AUDIENCES,
    SUMMARY_LENGTHS
)

from models import (
    MeetingAnalysis,
    AnalysisMetadata,
    MeetingRecord
)

from metrics import (
    check_request,
    calculate_cost,
    calculate_effective_tps
)


# ==========================================
# API CLIENT
# ==========================================

def create_client() -> OpenAI:

    if not API_KEY:
        raise ValueError(
            "Missing OPENROUTER_API_KEY."
        )

    return OpenAI(
        base_url=BASE_URL,
        api_key=API_KEY,
        timeout=REQUEST_TIMEOUT,
        max_retries=MAX_RETRIES
    )


# ==========================================
# INPUT VALIDATION
# ==========================================

def validate_input(
    title: str,
    transcript: str,
    audience: str,
    length: str
) -> None:

    if not title.strip():
        raise ValueError(
            "Meeting title is required."
        )

    if not transcript.strip():
        raise ValueError(
            "Meeting transcript is required."
        )

    if audience not in AUDIENCES:
        raise ValueError(
            "Invalid target audience."
        )

    if length not in SUMMARY_LENGTHS:
        raise ValueError(
            "Invalid summary length."
        )


# ==========================================
# MEETING ANALYSIS ENGINE
# ==========================================

def analyze_meeting(
    client: OpenAI,
    title: str,
    transcript: str,
    audience: str = "manager",
    length: str = "medium",
    meeting_date: date | None = None
) -> dict:

    # --------------------------------------
    # 1. Validate input
    # --------------------------------------

    try:

        validate_input(
            title,
            transcript,
            audience,
            length
        )

    except ValueError as e:

        return {
            "success": False,
            "api_attempted": False,
            "error": str(e)
        }

    title = title.strip()
    transcript = transcript.strip()

    # --------------------------------------
    # 2. Prepare instructions and schema
    # --------------------------------------

    instructions = build_instructions(
        audience=audience,
        length=length,
        meeting_date=meeting_date
    )

    schema = MeetingAnalysis.model_json_schema()

    max_output = TOKEN_LIMITS[length]

    # --------------------------------------
    # 3. Preflight validation
    # --------------------------------------

    preflight = check_request(
        instructions=instructions,
        transcript=transcript,
        schema=schema,
        max_output=max_output
    )

    if not preflight["fits"]:

        return {
            "success": False,
            "api_attempted": False,
            "preflight": preflight,
            "error": "Request exceeds context budget."
        }

    if not preflight["within_budget"]:

        return {
            "success": False,
            "api_attempted": False,
            "preflight": preflight,
            "error": "Estimated request cost exceeds spending limit."
        }

    # --------------------------------------
    # 4. Initialize performance tracking
    # --------------------------------------

    start_time = time.perf_counter()

    tracking = {
        "api_attempted": True,
        "preflight": preflight,
        "estimated_cost": preflight["estimated_cost"]
    }

    try:

        # ----------------------------------
        # 5. Send LLM request
        # ----------------------------------

        response = client.chat.completions.create(

            model=MODEL,

            messages=[
                {
                    "role": "system",
                    "content": instructions
                },
                {
                    "role": "user",
                    "content": transcript
                }
            ],

            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "meeting_analysis",
                    "strict": True,
                    "schema": schema
                }
            },

            extra_body={
                "provider": {
                    "require_parameters": True
                }
            },

            max_tokens=max_output
        )

        # ----------------------------------
        # 6. Extract usage and performance
        # ----------------------------------

        latency = time.perf_counter() - start_time

        usage = response.usage

        input_tokens = (
            usage.prompt_tokens if usage else None
        )

        output_tokens = (
            usage.completion_tokens if usage else None
        )

        total_tokens = (
            usage.total_tokens if usage else None
        )

        actual_cost_estimate = (
            calculate_cost(
                input_tokens,
                output_tokens
            )
            if input_tokens is not None
            and output_tokens is not None
            else None
        )

        effective_tps = calculate_effective_tps(
            output_tokens,
            latency
        )

        tracking.update({
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "latency": round(latency, 2),
            "actual_cost_estimate": actual_cost_estimate,
            "effective_tps": effective_tps
        })

        # ----------------------------------
        # 7. Validate response
        # ----------------------------------

        if not response.choices:

            raise ValueError(
                "No response choices received."
            )

        choice = response.choices[0]

        if choice.finish_reason != "stop":

            raise ValueError(
                f"Incomplete generation: {choice.finish_reason}"
            )

        raw_response = (
            choice.message.content or ""
        ).strip()

        if not raw_response:

            raise ValueError(
                "The model returned an empty response."
            )

        analysis = MeetingAnalysis.model_validate_json(
            raw_response
        )

        # ----------------------------------
        # 8. Create metadata object
        # ----------------------------------

        metadata = AnalysisMetadata(
            model=response.model,
            response_id=response.id,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            latency=round(latency, 2),
            estimated_cost=preflight["estimated_cost"],
            actual_cost_estimate=actual_cost_estimate,
            effective_tps=effective_tps,
            finish_reason=choice.finish_reason,
            validation="passed"
        )

        # ----------------------------------
        # 9. Create complete meeting record
        # ----------------------------------

        record = MeetingRecord(
            title=title,
            meeting_date=meeting_date,
            audience=audience,
            summary_length=length,
            analysis=analysis,
            metadata=metadata
        )

        return {
            **tracking,
            "success": True,
            "record": record
        }

    # ======================================
    # ERROR HANDLING
    # ======================================

    except ValidationError as e:

        error = (
            f"Structured data validation failed:\n{e}"
        )

    except RateLimitError:

        error = "Rate limit exceeded."

    except AuthenticationError:

        error = (
            "Authentication failed. Check your API key."
        )

    except APIConnectionError:

        error = "Unable to connect to OpenRouter."

    except OpenAIError as e:

        error = f"API request failed: {e}"

    except ValueError as e:

        error = str(e)

    tracking.setdefault(
        "latency",
        round(time.perf_counter() - start_time, 2)
    )

    return {
        **tracking,
        "success": False,
        "error": error
    }