import csv
import io
import re

from models import MeetingRecord


# ==========================================
# FILENAME GENERATION
# ==========================================

def generate_filename(
    record: MeetingRecord,
    extension: str
) -> str:

    safe_title = re.sub(
        r"[^a-zA-Z0-9]+",
        "-",
        record.title
    ).strip("-").lower()

    safe_title = safe_title[:80] or "meeting"

    short_id = record.meeting_id[:8]

    return f"{safe_title}-{short_id}.{extension}"


# ==========================================
# MARKDOWN EXPORT
# ==========================================

def export_markdown(record: MeetingRecord) -> str:

    analysis = record.analysis

    meeting_date = (
        record.meeting_date.isoformat()
        if record.meeting_date
        else "Not specified"
    )

    lines = [
        f"# {record.title}",
        "",
        f"**Meeting date:** {meeting_date}",
        f"**Audience:** {record.audience.title()}",
        f"**Detail level:** {record.summary_length.title()}",
        "",
        "## Participants",
        ""
    ]

    if analysis.participants:

        for participant in analysis.participants:

            role = participant.role or "Not specified"

            lines.append(
                f"- {participant.name} — {role}"
            )

    else:

        lines.append("No participants identified.")

    lines.extend([
        "",
        "## Executive Summary",
        "",
        analysis.executive_summary
    ])

    sections = [
        ("Key Discussion Points", analysis.discussion_points),
        ("Decisions Made", analysis.decisions)
    ]

    for heading, items in sections:

        lines.extend(["", f"## {heading}", ""])

        if items:

            for item in items:
                lines.append(f"- {item}")

        else:

            lines.append("None identified.")

    lines.extend(["", "## Action Items", ""])

    if analysis.action_items:

        for action in analysis.action_items:

            owner = action.owner or "Not specified"

            deadline = (
                action.deadline.isoformat()
                if action.deadline
                else "Not specified"
            )

            lines.extend([
                f"- **Task:** {action.task}",
                f"  - **Owner:** {owner}",
                f"  - **Deadline:** {deadline}",
                ""
            ])

    else:

        lines.append("None identified.")

    sections = [
        ("Unresolved Issues", analysis.unresolved_issues),
        ("Risks", analysis.risks)
    ]

    for heading, items in sections:

        lines.extend(["", f"## {heading}", ""])

        if items:

            for item in items:
                lines.append(f"- {item}")

        else:

            lines.append("None identified.")

    next_meeting = (
        analysis.next_meeting.isoformat()
        if analysis.next_meeting
        else "Not specified"
    )

    lines.extend([
        "",
        "## Next Meeting",
        "",
        next_meeting
    ])

    return "\n".join(lines)


# ==========================================
# JSON EXPORT
# ==========================================

def export_json(record: MeetingRecord) -> str:

    return record.model_dump_json(indent=2)


# ==========================================
# CSV EXPORT
# ==========================================

def safe_csv_value(value: str) -> str:

    # Prevent spreadsheet formula interpretation.

    if value.lstrip().startswith(
        ("=", "+", "-", "@", "\t", "\r", "\n")
    ):
        return "'" + value

    return value


def export_csv(record: MeetingRecord) -> str:

    output = io.StringIO()

    writer = csv.DictWriter(
        output,
        fieldnames=[
            "meeting_title",
            "task",
            "owner",
            "deadline"
        ]
    )

    writer.writeheader()

    for action in record.analysis.action_items:

        writer.writerow({
            "meeting_title": safe_csv_value(record.title),
            "task": safe_csv_value(action.task),
            "owner": safe_csv_value(action.owner or ""),
            "deadline": (
                action.deadline.isoformat()
                if action.deadline
                else ""
            )
        })

    return output.getvalue()