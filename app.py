import streamlit as st
from pathlib import Path

from config import (
    APP_NAME,
    APP_VERSION,
    SAMPLES_DIR,
    SUPPORTED_FILE_TYPES,
    AUDIENCES,
    SUMMARY_LENGTHS,
    DEFAULT_AUDIENCE,
    DEFAULT_LENGTH
)

from analyzer import create_client, analyze_meeting

from exporters import (
    export_markdown,
    export_json,
    export_csv,
    generate_filename
)


# ==========================================
# APPLICATION SETUP
# ==========================================

st.set_page_config(
    page_title=APP_NAME,
    page_icon="📋",
    layout="wide"
)

if "record" not in st.session_state:
    st.session_state.record = None

st.title(APP_NAME)

st.caption(
    f"AI-powered business meeting analysis | v{APP_VERSION}"
)

st.write(
    "Transform meeting transcripts into structured "
    "summaries, decisions and action items."
)


# ==========================================
# SECTION 1 — MEETING INPUT
# ==========================================

st.divider()
st.header("01 — Meeting Input")

source = st.radio(
    "Transcript Source",
    ["Paste Text", "Upload File", "Sample Meeting"],
    horizontal=True
)

transcript = ""
suggested_title = ""


# Paste text

if source == "Paste Text":

    transcript = st.text_area(
        "Meeting Transcript",
        height=250,
        max_chars=120000,
        placeholder="Paste your meeting transcript here..."
    )


# Upload file

elif source == "Upload File":

    uploaded_file = st.file_uploader(
        "Upload Meeting Transcript",
        type=SUPPORTED_FILE_TYPES
    )

    if uploaded_file is not None:

        suggested_title = Path(uploaded_file.name).stem

        if uploaded_file.size > 500_000:

            st.error("File exceeds the 500 KB limit.")

        else:

            try:
                transcript = uploaded_file.getvalue().decode(
                    "utf-8-sig"
                )

            except UnicodeDecodeError:
                st.error("Please upload a UTF-8 text file.")


# Sample meeting

else:

    samples = sorted(
        path for path in SAMPLES_DIR.glob("*")
        if path.is_file()
        and path.suffix.lower() in [".txt", ".md"]
    )

    if samples:

        sample = st.selectbox(
            "Select Sample Meeting",
            samples,
            format_func=lambda path: path.stem
        )

        suggested_title = sample.stem

        try:
            transcript = sample.read_text(encoding="utf-8")

        except (OSError, UnicodeError):
            st.error("Unable to read the sample transcript.")

    else:
        st.warning("No sample meetings available.")


# Meeting information

title = st.text_input(
    "Meeting Title",
    value=suggested_title,
    key=f"title-{source}-{suggested_title}"
)

if transcript:

    st.caption(
        f"{len(transcript.split()):,} words | "
        f"{len(transcript):,} characters"
    )

    if source != "Paste Text":

        with st.expander("Preview Transcript"):
            st.text(transcript)


# Analysis preferences

col1, col2, col3 = st.columns(3)

audience = col1.selectbox(
    "Target Audience",
    AUDIENCES,
    index=AUDIENCES.index(DEFAULT_AUDIENCE),
    format_func=str.title
)

length = col2.selectbox(
    "Summary Length",
    SUMMARY_LENGTHS,
    index=SUMMARY_LENGTHS.index(DEFAULT_LENGTH),
    format_func=str.title
)

meeting_date = col3.date_input(
    "Meeting Date (Optional)",
    value=None
)

authorized = st.checkbox(
    "I am authorized to submit this transcript "
    "to an external AI provider."
)

st.caption(
    "Use fictional or authorized transcripts. "
    "Meeting results are not saved to a permanent database."
)


# Analyze meeting

if st.button(
    "Analyze Meeting",
    type="primary",
    use_container_width=True,
    disabled=(
        not transcript.strip()
        or not title.strip()
        or not authorized
    )
):

    st.session_state.record = None

    if len(transcript) > 120000:

        st.error("Transcript exceeds the input limit.")

    else:

        try:

            client = create_client()

            with st.spinner("Analyzing meeting..."):

                result = analyze_meeting(
                    client=client,
                    title=title,
                    transcript=transcript,
                    audience=audience,
                    length=length,
                    meeting_date=meeting_date
                )

            if result["success"]:

                st.session_state.record = result["record"]

            else:
                st.error(result["error"])

        except ValueError as e:
            st.error(str(e))


# ==========================================
# SECTION 2 — MEETING ANALYSIS
# ==========================================

record = st.session_state.record

if record is not None:

    analysis = record.analysis
    metadata = record.metadata

    st.divider()
    st.header("02 — Meeting Analysis")

    st.subheader(record.title)

    st.caption(
        f"Audience: {record.audience.title()} | "
        f"Detail: {record.summary_length.title()}"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Participants", len(analysis.participants))
    col2.metric("Decisions", len(analysis.decisions))
    col3.metric("Action Items", len(analysis.action_items))
    col4.metric("Open Issues", len(analysis.unresolved_issues))

    st.subheader("Executive Summary")
    st.text(analysis.executive_summary)

    tabs = st.tabs([
        "Participants",
        "Discussions",
        "Decisions",
        "Action Items",
        "Issues & Risks",
        "JSON"
    ])

    with tabs[0]:

        if analysis.participants:

            st.dataframe(
                [
                    {
                        "Name": person.name,
                        "Role": person.role or "Not specified"
                    }
                    for person in analysis.participants
                ],
                hide_index=True,
                use_container_width=True
            )

        else:
            st.caption("No participants identified.")

    with tabs[1]:

        for item in analysis.discussion_points:
            st.text(f"• {item}")

        if not analysis.discussion_points:
            st.caption("None identified.")

    with tabs[2]:

        for item in analysis.decisions:
            st.text(f"• {item}")

        if not analysis.decisions:
            st.caption("None identified.")

    with tabs[3]:

        if analysis.action_items:

            st.dataframe(
                [
                    {
                        "Task": action.task,
                        "Owner": action.owner or "Not specified",
                        "Deadline": str(
                            action.deadline or "Not specified"
                        )
                    }
                    for action in analysis.action_items
                ],
                hide_index=True,
                use_container_width=True
            )

        else:
            st.caption("No action items identified.")

    with tabs[4]:

        st.subheader("Unresolved Issues")

        for item in analysis.unresolved_issues:
            st.text(f"• {item}")

        if not analysis.unresolved_issues:
            st.caption("None identified.")

        st.subheader("Risks")

        for item in analysis.risks:
            st.text(f"• {item}")

        if not analysis.risks:
            st.caption("None identified.")

    with tabs[5]:

        st.json(analysis.model_dump(mode="json"))

    st.write(
        f"**Next Meeting:** "
        f"{analysis.next_meeting or 'Not specified'}"
    )

    st.caption(
        "Review AI-generated information before using "
        "it for business decisions."
    )

    # Downloads

    st.subheader("Download Results")

    col1, col2, col3 = st.columns(3)

    col1.download_button(
        "Markdown",
        data=export_markdown(record),
        file_name=generate_filename(record, "md"),
        mime="text/markdown",
        use_container_width=True
    )

    col2.download_button(
        "JSON",
        data=export_json(record),
        file_name=generate_filename(record, "json"),
        mime="application/json",
        use_container_width=True
    )

    col3.download_button(
        "CSV — Action Items",
        data=export_csv(record),
        file_name=generate_filename(record, "csv"),
        mime="text/csv",
        use_container_width=True
    )


    # ======================================
    # SECTION 3 — TECHNICAL PERFORMANCE
    # ======================================

    st.divider()
    st.header("03 — Technical Performance")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Input Tokens", metadata.input_tokens or "N/A")
    col2.metric("Output Tokens", metadata.output_tokens or "N/A")
    col3.metric("Total Tokens", metadata.total_tokens or "N/A")
    col4.metric("Latency", f"{metadata.latency:.2f}s")

    col1, col2, col3, col4 = st.columns(4)

    cost = metadata.actual_cost_estimate
    budget = metadata.estimated_cost
    tps = metadata.effective_tps

    col1.metric(
        "Estimated Cost",
        f"${cost:.6f}" if cost is not None else "N/A"
    )

    col2.metric(
        "Budgeted Cost",
        f"${budget:.6f}" if budget is not None else "N/A"
    )

    col3.metric(
        "Effective TPS",
        f"{tps:.2f}" if tps is not None else "N/A"
    )

    col4.metric(
        "Validation",
        metadata.validation.title()
    )

    st.text(f"Model: {metadata.model}")

    with st.expander("API Response Metadata"):
        st.json(metadata.model_dump(mode="json"))

    st.caption(
        "Costs are estimates based on configured token prices, "
        "not verified billing charges."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Meeting Summary | Python · OpenRouter · Pydantic · Streamlit"
)