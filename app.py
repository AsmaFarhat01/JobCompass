import streamlit as st
import time
from io import BytesIO
from urllib.parse import quote_plus

from graph import phase1_app, phase2_app


def run_with_retry(graph, state):
    try:
        return graph.invoke(state)
    except Exception:
        time.sleep(2)
        return graph.invoke(state)


def show_error(exc):
    error_text = str(exc)
    error_lower = error_text.lower()
    if any(term in error_lower for term in ("429", "quota", "rate")):
        message = "The AI service is busy right now. Wait a minute and try again. ⏳"
    elif any(term in error_lower for term in ("api key", "api_key", "401", "403")):
        message = "There is a problem with an API key. Check your .env file. 🔑"
    elif any(term in error_lower for term in ("timeout", "connection", "network")):
        message = "Network problem. Check your internet and try again. 📡"
    else:
        message = "Something went wrong. Please try again."

    st.error(message)
    with st.expander("Technical details"):
        st.write(error_text)


THRESHOLD = 70  # TODO: change back to 70


def extract_text(uploaded_file):
    if uploaded_file is None:
        return ""

    name = uploaded_file.name.lower()
    file_bytes = uploaded_file.getvalue()

    if name.endswith(".pdf"):
        from pypdf import PdfReader

        reader = PdfReader(BytesIO(file_bytes))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if name.endswith(".docx"):
        from docx import Document

        document = Document(BytesIO(file_bytes))
        paragraphs = [paragraph.text for paragraph in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                paragraphs.append(" | ".join(cell.text for cell in row.cells))
        return "\n".join(paragraphs)

    if name.endswith(".txt"):
        return file_bytes.decode("utf-8", errors="replace")

    return ""


st.set_page_config(page_title="JobCompass", page_icon="🧭", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@400;600;800&display=swap');

    html, body, [class*="css"], p, label, input, textarea, button,
    [data-testid="stCaptionContainer"], [data-testid="stAlert"] p,
    [data-testid="stAlert"] span, div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary p, div[data-baseweb="tab"] p {
        font-family: "Nunito", sans-serif;
        font-size: 17px;
        color: #12343B;
    }

    h1, h2, h3, .jc-score-number, .stButton > button,
    .stLinkButton > a, [data-testid="stBaseButton"] {
        font-family: "Fredoka", sans-serif;
        color: #12343B;
    }

    h1 {
        font-size: 3.2rem;
        font-weight: 700;
        text-decoration: underline wavy #FF6B57;
        text-underline-offset: 8px;
    }

    h2, h3, .jc-section-heading {
        font-size: 1.6rem;
        font-weight: 700;
    }

    .jc-section-heading {
        display: inline-block;
        background: #FFE08A;
        border-radius: 999px;
        padding: 7px 14px;
        margin: 14px 0;
    }

    .stCaption, caption, small,
    [data-testid="stCaptionContainer"] {
        font-size: 15px;
        color: #12343B;
    }

    .jc-card {
        background: #FFFFFF;
        border: 2.5px solid #12343B;
        border-radius: 18px;
        box-shadow: 5px 5px 0 #12343B;
        padding: 16px;
        margin-bottom: 12px;
        color: #12343B;
        transition: transform 0.2s ease;
    }

    .jc-card:hover {
        transform: translateY(-4px);
    }

    .jc-card-ats { background: #FFD6CC; }
    .jc-card-job { background: #BFEDE7; }
    .jc-card-recruiter { background: #FFE08A; }
    .jc-card-outreach { background: #E4D9FF; }

    .jc-change-up,
    .jc-change-down {
        border: 1.5px solid #12343B;
        border-radius: 999px;
        display: inline-block;
        padding: 3px 9px;
        color: #12343B;
        font-weight: 800;
        font-size: 15px;
    }

    .jc-change-up { background: #BDEBC8; }
    .jc-change-down { background: #FFD9A8; }

    .jc-progress-track {
        background: #FFFFFF;
        border: 1.5px solid #12343B;
        border-radius: 999px;
        height: 14px;
        overflow: hidden;
        margin-top: 12px;
    }

    .jc-progress-fill {
        height: 100%;
        border-radius: 999px;
    }

    .jc-progress-ats { background: #D95F4A; }
    .jc-progress-job { background: #269A8E; }
    .jc-progress-recruiter { background: #C58D16; }

    .jc-badge {
        background: #FFFFFF;
        border: 1.5px solid #12343B;
        color: #12343B;
        border-radius: 999px;
        display: inline-block;
        padding: 4px 10px;
        font-family: "Fredoka", sans-serif;
        font-weight: 700;
        font-size: 15px;
    }

    .jc-score-number {
        font-size: 3rem;
        line-height: 1;
        font-weight: 700;
    }

    .jc-secondary {
        color: #12343B;
        font-size: 17px;
    }

    .jc-contact-name {
        color: #12343B;
        font-weight: 800;
        margin-bottom: 10px;
    }

    div[data-testid="stExpander"] {
        background: #FFFFFF;
        border: 2.5px solid #12343B;
        border-radius: 18px;
        box-shadow: 5px 5px 0 #12343B;
    }

    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary p,
    div[data-baseweb="tab"] p,
    div[data-testid="stTextInput"] label,
    div[data-testid="stTextArea"] label,
    div[data-testid="stFileUploader"] label {
        color: #12343B;
        font-size: 17px;
        font-weight: 800;
    }

    div[data-testid="stTextInput"] input,
    div[data-testid="stTextArea"] textarea {
        color: #12343B;
        background: #FFFFFF;
        border: 2px solid #12343B;
        border-radius: 14px;
        font-size: 17px;
    }

    div[data-testid="stTextArea"]:has(textarea[aria-label="Outreach message"]) textarea {
        background: #E4D9FF;
        box-shadow: 5px 5px 0 #12343B;
    }

    .stButton > button,
    .stLinkButton > a,
    [data-testid="stBaseButton"] {
        background: #FF6B57;
        color: #12343B;
        font-size: 18px;
        font-weight: 700;
        border: 2.5px solid #12343B;
        border-radius: 14px;
        box-shadow: 4px 4px 0 #12343B;
        padding: 0.7rem 1.2rem;
        transition: transform 0.12s ease, box-shadow 0.12s ease;
    }

    .stButton > button:hover,
    .stLinkButton > a:hover {
        background: #FF6B57;
        color: #12343B;
        transform: translate(2px, 2px);
        box-shadow: 2px 2px 0 #12343B;
        animation: jc-wiggle 0.35s ease-in-out 1;
    }

    .stButton > button:disabled {
        background: #FFFFFF;
        color: #12343B;
        box-shadow: 2px 2px 0 #12343B;
        opacity: 0.65;
    }

    .jc-hero {
        display: flex;
        align-items: center;
        gap: 14px;
        background: linear-gradient(135deg, #FFD6CC, #FFE08A);
        border: 2.5px solid #12343B;
        border-radius: 18px;
        box-shadow: 5px 5px 0 #12343B;
        padding: 14px 18px;
        margin: 10px 0 18px 0;
        color: #12343B;
        font-size: 17px;
        font-weight: 800;
    }

    .jc-hero-emoji {
        display: inline-block;
        font-size: 28px;
        animation: jc-float 3s ease-in-out infinite;
    }

    .jc-trail {
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        margin: 8px 0 22px 0;
    }

    .jc-stop {
        flex: 1;
        text-align: center;
        position: relative;
        color: #12343B;
        font-family: "Fredoka", sans-serif;
        font-weight: 700;
    }

    .jc-stop:not(:last-child)::after {
        content: "";
        position: absolute;
        top: 20px;
        left: 66%;
        width: 68%;
        border-top: 3px dashed #12343B;
    }

    .jc-circle {
        width: 44px;
        height: 44px;
        margin: 0 auto 7px auto;
        border: 2.5px solid #12343B;
        border-radius: 50%;
        background: #FFFFFF;
        display: grid;
        place-items: center;
        color: #12343B;
        font-family: "Fredoka", sans-serif;
        font-weight: 700;
    }

    .jc-circle-complete { background: #BFEDE7; }
    .jc-circle-current { background: #FF6B57; }

    .jc-sticker {
        display: inline-block;
        border: 2px solid #12343B;
        border-radius: 999px;
        padding: 5px 10px;
        margin: 8px 8px 8px 0;
        color: #12343B;
        font-family: "Fredoka", sans-serif;
        font-weight: 700;
    }

    .jc-sticker-yellow {
        background: #FFE08A;
        transform: rotate(-3deg);
    }

    .jc-sticker-lavender {
        background: #E4D9FF;
        transform: rotate(2deg);
    }

    .jc-gauge {
        text-align: center;
        margin: 10px 0;
    }

    .jc-gauge-label {
        color: #12343B;
        font-family: "Fredoka", sans-serif;
        font-size: 18px;
        font-weight: 700;
    }

    @keyframes jc-float {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-7px); }
    }

    @keyframes jc-wiggle {
        0%, 100% { rotate: 0deg; }
        25% { rotate: -2deg; }
        75% { rotate: 2deg; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🧭 JobCompass")

st.markdown(
    '<div class="jc-hero"><span class="jc-hero-emoji">🧭</span>'
    '<span>Find your direction before you apply.</span></div>',
    unsafe_allow_html=True,
)

result = st.session_state.get("result")
phase2_result = st.session_state.get("phase2_result")

if phase2_result:
    current_stop = 3
elif result:
    current_stop = 2
else:
    current_stop = 1

st.markdown(
    '<div class="jc-trail">'
    + "".join(
        f'<div class="jc-stop">'
        f'<div class="jc-circle '
        + ("jc-circle-complete" if stop < current_stop else "jc-circle-current" if stop == current_stop else "")
        + f'">{("✓" if stop < current_stop else stop)}</div>'
        + (
            "1 Analyze 🔍" if stop == 1 else
            "2 Confirm 🏢" if stop == 2 else
            "3 Reach out ✉️"
        )
        + "</div>"
        for stop in (1, 2, 3)
    )
    + "</div>",
    unsafe_allow_html=True,
)

if not result:
    st.markdown(
        '<div class="jc-card">Your adventure starts here! 🌟 '
        'Drop in a job post and resume, then give the compass a spin.</div>',
        unsafe_allow_html=True,
    )

col1, col2 = st.columns(2)
with col1:
    jd_file = st.file_uploader(
        "Upload job description",
        type=["pdf", "docx", "txt"],
        key="jd_file",
    )
    jd_file_text = extract_text(jd_file)
    if jd_file is not None and not jd_file_text.strip():
        st.warning("The job description file could not be read.")
    jd_pasted = st.text_area("Job description", height=260)
    jd_text = jd_file_text if jd_file is not None else jd_pasted
with col2:
    resume_file = st.file_uploader(
        "Upload resume",
        type=["pdf", "docx", "txt"],
        key="resume_file",
    )
    resume_file_text = extract_text(resume_file)
    if resume_file is not None and not resume_file_text.strip():
        st.warning("The resume file could not be read.")
    resume_pasted = st.text_area("Resume", height=260)
    resume_text = resume_file_text if resume_file is not None else resume_pasted

jd_ready = len(jd_text.strip()) >= 100
resume_ready = len(resume_text.strip()) >= 100

if not jd_ready:
    st.warning("Add your job description to continue 📋")
if not resume_ready:
    st.warning("Add your resume to continue 📄")

if st.button("Analyze", type="primary", disabled=not (jd_ready and resume_ready)):
    try:
        with st.spinner("Opening your job map and polishing the resume... 🔍✨"):
            result = run_with_retry(phase1_app, {
                "jd_text": jd_text,
                "resume_text": resume_text,
            })
        if (
            result["ats_score_after"] == 0
            and result["job_fit_score_after"] == 0
            and result["recruiter_score_after"] == 0
        ):
            st.error("The analysis may have failed. Please check the job description and resume inputs.")
        else:
            st.session_state.result = result
            st.session_state.pop("company_input", None)
            st.session_state.pop("phase2_result", None)
    except Exception as exc:
        show_error(exc)

result = st.session_state.get("result")

if result:
    ats_before = result["ats_score_before"]
    job_fit_before = result["job_fit_score_before"]
    recruiter_before = result["recruiter_score_before"]

    ats_after = result["ats_score_after"]
    job_fit_after = result["job_fit_score_after"]
    recruiter_after = result["recruiter_score_after"]
    weighted_score = ats_after * 0.3 + job_fit_after * 0.4 + recruiter_after * 0.3

    st.markdown(
        '<div class="jc-section-heading">📊 Score comparison</div>',
        unsafe_allow_html=True,
    )
    ats_col, job_fit_col, recruiter_col = st.columns(3)

    score_cards = [
        ("ATS", "📄", ats_before, ats_after),
        ("Job fit", "🎯", job_fit_before, job_fit_after),
        ("Recruiter", "🤝", recruiter_before, recruiter_after),
    ]

    for column, (label, emoji, before, after) in zip(
        (ats_col, job_fit_col, recruiter_col),
        score_cards,
    ):
        change = after - before
        change_class = "jc-change-up" if change >= 0 else "jc-change-down"
        change_text = f"+{change}" if change >= 0 else str(change)
        card_class = {
            "ATS": "jc-card-ats",
            "Job fit": "jc-card-job",
            "Recruiter": "jc-card-recruiter",
        }[label]
        progress_class = {
            "ATS": "jc-progress-ats",
            "Job fit": "jc-progress-job",
            "Recruiter": "jc-progress-recruiter",
        }[label]
        with column:
            st.markdown(
                f"""
                <div class="jc-card {card_class}">
                    <span class="jc-badge">{emoji} {label}</span>
                    <div style="margin-top:14px;">
                        <span class="jc-secondary">Before</span>
                        <span class="jc-score-number">{before}</span>
                        &nbsp;&nbsp;&nbsp;
                        <span class="jc-secondary">After</span>
                        <span class="jc-score-number">{after}</span>
                    </div>
                    <div class="{change_class}" style="margin-top:8px;">
                        {change_text} change
                    </div>
                    <div class="jc-progress-track">
                        <div class="jc-progress-fill {progress_class}" style="width:{after}%;"></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.markdown(
        f'<div class="jc-card"><strong>Weighted score</strong>: '
        f'<span class="jc-score-number" style="margin-left:10px;">'
        f'{weighted_score:.1f}</span></div>',
        unsafe_allow_html=True,
    )

    gauge_score = max(0, min(100, weighted_score))
    if gauge_score <= THRESHOLD:
        gauge_angle = -70 + (gauge_score / THRESHOLD) * 70
    else:
        gauge_angle = ((gauge_score - THRESHOLD) / (100 - THRESHOLD)) * 70
    gauge_label = (
        "Full speed ahead! 🚀"
        if gauge_score >= THRESHOLD
        else "Hold on, maybe pick another route 🧭"
    )
    st.markdown(
        f"""
        <div class="jc-gauge">
            <svg width="220" height="140" viewBox="0 0 220 140" role="img" aria-label="Compass gauge">
                <path d="M20 120 A90 90 0 0 1 200 120" fill="#FFFFFF" stroke="#12343B" stroke-width="12"/>
                <path d="M20 120 A90 90 0 0 1 110 30" fill="none" stroke="#FF6B57" stroke-width="12"/>
                <path d="M110 30 A90 90 0 0 1 200 120" fill="none" stroke="#BFEDE7" stroke-width="12"/>
                <g style="transform-origin:110px 120px;transform:rotate({gauge_angle:.1f}deg);transition:transform 1.2s ease;">
                    <polygon points="110,46 102,120 110,128 118,120" fill="#12343B"/>
                    <circle cx="110" cy="120" r="9" fill="#FFE08A" stroke="#12343B" stroke-width="3"/>
                </g>
            </svg>
            <div class="jc-gauge-label">{gauge_label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<span class="jc-sticker jc-sticker-yellow">Resume rewritten ✨</span>'
        '<span class="jc-sticker jc-sticker-lavender">Facts only 🔒</span>',
        unsafe_allow_html=True,
    )
    if weighted_score >= THRESHOLD:
        if not st.session_state.get("balloons_shown"):
            st.balloons()
            st.session_state.balloons_shown = True
        st.success("Your compass is pointing this way — this looks like a strong match!")
    else:
        st.markdown(
            '<p style="color:#12343B;font-weight:800;">'
            "A gentle heads-up: this role may not be the best fit right now."
            "</p>",
            unsafe_allow_html=True,
        )

    with st.expander("Rewritten resume"):
        st.write(result["rewritten_resume"])

    company_name = result["jd_analysis"].get("company_name")
    if "company_input" not in st.session_state:
        st.session_state.company_input = company_name or ""

    company = st.text_input(
        "Confirm the employer (the company hiring, not the job board)",
        key="company_input",
    )

    find_disabled = not company.strip()
    if st.button(
        "Find my contact & write a friendly hello!",
        type="primary",
        disabled=find_disabled,
    ):
        try:
            with st.spinner("Following the trail to the right person... 🧭  Crafting a friendly hello... ✍️"):
                phase2_result = run_with_retry(phase2_app, {
                    **result,
                    "company_override": company,
                })
            st.session_state.phase2_result = phase2_result
            st.balloons()
        except Exception as exc:
            show_error(exc)

    phase2_result = st.session_state.get("phase2_result")
    if phase2_result:
        st.markdown(
            '<div class="jc-card jc-card-outreach">'
            '<strong>Message ready! 🎉 Edit it, make it yours.</strong>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="jc-section-heading">🤝 Potential contacts</div>',
            unsafe_allow_html=True,
        )
        search_results = phase2_result.get("hiring_manager", [])
        linkedin_results = [
            item for item in search_results
            if "linkedin.com/in/" in item.get("url", "").lower()
        ]

        if linkedin_results:
            for item in linkedin_results:
                title = item.get("title", "LinkedIn profile")
                cleaned_title = title.replace(" | LinkedIn", "").replace(" - LinkedIn", "").strip()
                st.markdown(
                    f'<div class="jc-card"><div class="jc-contact-name">'
                    f'{cleaned_title}</div></div>',
                    unsafe_allow_html=True,
                )
                st.link_button("Open profile", item["url"])
        else:
            st.markdown(
                '<div class="jc-card">No LinkedIn profiles came up in the search. '
                "You can still take a look for the right person.</div>",
                unsafe_allow_html=True,
            )
            search_url = (
                "https://www.linkedin.com/search/results/people/?keywords="
                f"{quote_plus(company + ' talent acquisition')}"
            )
            st.link_button("Search LinkedIn", search_url)

        st.text_area(
            "Outreach message",
            value=phase2_result.get("outreach_message", ""),
            height=220,
        )