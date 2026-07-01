from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

import requests
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_PATH = PROJECT_ROOT / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

from resume_analyzer.document_loader import read_uploaded_file  # noqa: E402
from resume_analyzer.models import AnalysisRequest  # noqa: E402
from resume_analyzer.sample_data import SAMPLE_JOB_DESCRIPTION, SAMPLE_RESUME  # noqa: E402
from resume_analyzer.service import ResumeAnalyzer  # noqa: E402


st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="AI",
    layout="wide",
    initial_sidebar_state="collapsed",
)

API_URL = os.getenv("RESUME_ANALYZER_API_URL")


def main() -> None:
    apply_theme()
    initialize_inputs()
    render_header()
    demo_mode = st.query_params.get("demo") == "1"

    with st.sidebar:
        st.header("Control Center")
        use_backend = st.toggle(
            "Use FastAPI backend",
            value=bool(API_URL),
            help="When disabled, Streamlit runs the same analyzer in-process.",
        )
        st.divider()
        st.metric("Service Layer", "FastAPI")
        st.metric("Interface", "Streamlit")
        st.metric("Analysis Engine", "Rules + Optional LLM")
        if st.button("Load sample data", width="stretch"):
            st.session_state["resume_text"] = SAMPLE_RESUME
            st.session_state["job_text"] = SAMPLE_JOB_DESCRIPTION
            st.rerun()

    resume_text, job_text = input_panel()
    action_left, action_right = st.columns([1, 3])
    with action_left:
        analyze_clicked = st.button("Analyze Resume", type="primary", width="stretch")
    with action_right:
        st.caption("Inputs remain local unless FastAPI mode is enabled and pointed at a backend URL.")

    if analyze_clicked or demo_mode:
        if len(resume_text.strip()) < 20 or len(job_text.strip()) < 20:
            st.error("Please provide both a resume and job description.")
            return
        with st.spinner("Analyzing resume against job description..."):
            response = run_analysis(resume_text, job_text, use_backend)
        render_analysis(response)


def initialize_inputs() -> None:
    st.session_state.setdefault("resume_text", SAMPLE_RESUME)
    st.session_state.setdefault("job_text", SAMPLE_JOB_DESCRIPTION)


def apply_theme() -> None:
    st.markdown(
        """
        <style>
        :root {
            --surface: #f7f8fb;
            --ink: #172033;
            --muted: #5d687c;
            --line: #d9deea;
            --blue: #2454a6;
            --teal: #0f766e;
            --amber: #a16207;
            --red: #b42318;
        }
        .stApp {
            background: linear-gradient(180deg, #ffffff 0%, var(--surface) 38%, #ffffff 100%);
            color: var(--ink);
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1280px;
        }
        h1, h2, h3 {
            letter-spacing: 0;
        }
        [data-testid="stMetric"] {
            background: #ffffff;
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 0.85rem 0.95rem;
            box-shadow: 0 6px 18px rgba(31, 41, 55, 0.05);
        }
        .workbench-header {
            border: 1px solid var(--line);
            border-radius: 8px;
            background: #ffffff;
            padding: 1.2rem 1.35rem;
            margin-bottom: 1rem;
        }
        .workbench-kicker {
            color: var(--blue);
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            margin-bottom: 0.25rem;
        }
        .workbench-title {
            font-size: 2rem;
            line-height: 1.15;
            font-weight: 760;
            margin: 0;
        }
        .workbench-subtitle {
            color: var(--muted);
            max-width: 820px;
            margin-top: 0.45rem;
            margin-bottom: 0;
        }
        .pill-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-top: 0.9rem;
        }
        .status-pill {
            border: 1px solid var(--line);
            border-radius: 999px;
            color: var(--ink);
            background: #f9fafb;
            padding: 0.28rem 0.65rem;
            font-size: 0.78rem;
            font-weight: 650;
        }
        .panel-label {
            color: var(--blue);
            font-size: 0.76rem;
            font-weight: 750;
            text-transform: uppercase;
            margin-bottom: 0.15rem;
        }
        .score-band {
            border: 1px solid var(--line);
            border-radius: 8px;
            background: #ffffff;
            padding: 1rem 1.1rem;
            margin-top: 0.9rem;
            margin-bottom: 0.8rem;
        }
        .score-label {
            color: var(--muted);
            font-size: 0.82rem;
            font-weight: 650;
        }
        .score-value {
            color: var(--ink);
            font-size: 2.35rem;
            font-weight: 780;
            line-height: 1;
        }
        .risk-low {
            color: var(--teal);
            font-weight: 760;
        }
        .risk-medium {
            color: var(--amber);
            font-weight: 760;
        }
        .risk-high {
            color: var(--red);
            font-weight: 760;
        }
        .section-note {
            color: var(--muted);
            font-size: 0.9rem;
            margin-bottom: 0.6rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.markdown(
        """
        <div class="workbench-header">
            <div class="workbench-kicker">Resume Intelligence Workbench</div>
            <h1 class="workbench-title">AI Resume Analyzer</h1>
            <p class="workbench-subtitle">
                Compare a resume against a target role, inspect the match logic, and generate
                practical next-step assets for job search or recruiting workflows.
            </p>
            <div class="pill-row">
                <span class="status-pill">ATS Scoring</span>
                <span class="status-pill">Skill Gap Detection</span>
                <span class="status-pill">Structured Outputs</span>
                <span class="status-pill">Evaluation Ready</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def input_panel() -> tuple[str, str]:
    left, right = st.columns(2)
    with left:
        st.markdown('<div class="panel-label">Candidate Input</div>', unsafe_allow_html=True)
        st.subheader("Resume")
        resume_upload = st.file_uploader("Upload resume", type=["txt", "pdf"], key="resume")
        resume_text = st.text_area(
            "Resume text",
            key="resume_text",
            height=320,
            label_visibility="collapsed",
        )
        if resume_upload:
            try:
                resume_text = read_uploaded_file(resume_upload)
                st.success(f"Loaded {resume_upload.name}")
            except ValueError as error:
                st.error(str(error))

    with right:
        st.markdown('<div class="panel-label">Role Input</div>', unsafe_allow_html=True)
        st.subheader("Job Description")
        jd_upload = st.file_uploader("Upload job description", type=["txt", "pdf"], key="jd")
        job_text = st.text_area(
            "Job description text",
            key="job_text",
            height=320,
            label_visibility="collapsed",
        )
        if jd_upload:
            try:
                job_text = read_uploaded_file(jd_upload)
                st.success(f"Loaded {jd_upload.name}")
            except ValueError as error:
                st.error(str(error))

    return resume_text, job_text


def run_analysis(resume_text: str, job_text: str, use_backend: bool) -> dict[str, Any]:
    payload = {
        "resume_text": resume_text,
        "job_description_text": job_text,
    }
    if use_backend and API_URL:
        response = requests.post(f"{API_URL.rstrip('/')}/analyze", json=payload, timeout=45)
        response.raise_for_status()
        return response.json()

    result = ResumeAnalyzer().analyze(AnalysisRequest(**payload))
    return result.model_dump()


def render_analysis(response: dict[str, Any]) -> None:
    scores = response["scores"]
    st.divider()
    render_score_band(scores)

    metric_cols = st.columns(4)
    metric_cols[0].metric("Skills", f"{scores['skills']}%")
    metric_cols[1].metric("Keywords", f"{scores['keywords']}%")
    metric_cols[2].metric("Experience", f"{scores['experience']}%")
    metric_cols[3].metric("ATS Readability", f"{scores['ats_readability']}%")

    overview, signals, gaps, rewrite, cover, interview, raw = st.tabs(
        [
            "Overview",
            "Extracted Signals",
            "Skill Gaps",
            "Rewrite",
            "Cover Letter",
            "Interview Prep",
            "Structured Output",
        ]
    )

    with overview:
        st.markdown('<div class="section-note">Decision support for the target role.</div>', unsafe_allow_html=True)
        left, right = st.columns(2)
        with left:
            st.subheader("Strengths")
            for item in response["strengths"]:
                st.success(item)
            st.subheader("ATS Findings")
            for item in response["ats_findings"]:
                st.info(item)
        with right:
            st.subheader("Weaknesses")
            for item in response["weaknesses"]:
                st.warning(item)
            st.subheader("Improvement Suggestions")
            for item in response["improvement_suggestions"]:
                st.write(f"- {item}")

    with signals:
        st.markdown('<div class="section-note">Parsed signals used by the scoring engine.</div>', unsafe_allow_html=True)
        resume_col, job_col = st.columns(2)
        with resume_col:
            st.subheader("Candidate Signals")
            st.json(response["extracted_resume"], expanded=False)
        with job_col:
            st.subheader("Role Signals")
            st.json(response["extracted_job"], expanded=False)

    with gaps:
        st.markdown('<div class="section-note">Missing signals are prioritized by job requirement type.</div>', unsafe_allow_html=True)
        st.subheader("Skill Gap Detection")
        if response["skill_gaps"]:
            st.dataframe(response["skill_gaps"], width="stretch")
        else:
            st.success("No major skill gaps detected.")
        st.subheader("Keyword Matching")
        st.dataframe(response["keyword_matches"], width="stretch")

    with rewrite:
        st.markdown('<div class="section-note">Rewrites keep the original claim but improve role alignment.</div>', unsafe_allow_html=True)
        st.subheader("Rewrite Bullet Points")
        for item in response["rewritten_bullets"]:
            st.markdown("**Original**")
            st.write(item["original"])
            st.markdown("**Improved**")
            st.write(item["rewritten"])
            st.caption(item["reason"])
            st.divider()

    with cover:
        st.markdown('<div class="section-note">Draft language for a targeted application.</div>', unsafe_allow_html=True)
        st.subheader("Cover Letter Draft")
        st.text_area("Draft", value=response["cover_letter_draft"], height=360, label_visibility="collapsed")

    with interview:
        st.markdown('<div class="section-note">Questions generated from the resume, role, and detected gaps.</div>', unsafe_allow_html=True)
        st.subheader("Generated Interview Questions")
        for question in response["interview_questions"]:
            st.write(f"- {question}")

    with raw:
        st.subheader("Structured Analysis JSON")
        st.json(response)


def render_score_band(scores: dict[str, int]) -> None:
    overall = scores["overall"]
    if overall >= 80:
        label = "Strong fit"
        risk_class = "risk-low"
    elif overall >= 60:
        label = "Moderate fit"
        risk_class = "risk-medium"
    else:
        label = "Needs targeted revision"
        risk_class = "risk-high"

    st.markdown(
        f"""
        <div class="score-band">
            <div class="score-label">Overall Match Score</div>
            <div class="score-value">{overall} / 100</div>
            <div class="{risk_class}">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.progress(overall / 100)


if __name__ == "__main__":
    main()
