import csv
import io
import json

import pytest

from models import (
    MeetingRecord,
    MeetingAnalysis,
    ActionItem,
    AnalysisMetadata
)

from exporters import (
    export_markdown,
    export_json,
    export_csv,
    generate_filename,
    safe_csv_value
)


@pytest.fixture
def record():

    return MeetingRecord(
        title="Test Meeting",
        audience="manager",
        summary_length="medium",

        analysis=MeetingAnalysis(
            participants=[],
            executive_summary="Project approved.",
            discussion_points=[],
            decisions=["Approve project"],
            action_items=[
                ActionItem(
                    task="Build prototype",
                    owner="Alex",
                    deadline="2026-12-07"
                )
            ],
            unresolved_issues=[],
            risks=[],
            next_meeting=None
        ),

        metadata=AnalysisMetadata(
            model="test-model",
            response_id="test-response",
            latency=5.0,
            finish_reason="stop"
        )
    )


def test_markdown_export(record):

    output = export_markdown(record)

    assert "# Test Meeting" in output
    assert "Build prototype" in output
    assert "Alex" in output


def test_json_export(record):

    output = json.loads(export_json(record))

    assert output["title"] == "Test Meeting"

    assert (
        output["analysis"]["action_items"][0]["owner"]
        == "Alex"
    )

    assert "transcript" not in output


def test_csv_export(record):

    output = export_csv(record)

    rows = list(
        csv.DictReader(io.StringIO(output))
    )

    assert len(rows) == 1
    assert rows[0]["owner"] == "Alex"
    assert rows[0]["deadline"] == "2026-12-07"


def test_filename(record):

    filename = generate_filename(record, "json")

    assert filename.startswith("test-meeting-")
    assert filename.endswith(".json")


def test_csv_formula_protection():

    assert safe_csv_value("=1+1") == "'=1+1"