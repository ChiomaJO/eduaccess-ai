from gtts import gTTS
import tempfile
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
from PIL import Image
from reportlab.pdfgen import canvas
import io
import os
import re

# -------- PAGE CONFIG --------

st.set_page_config(
    page_title="EduAccess AI",
    page_icon="🏫",
    layout="wide"
)

# -------- LOAD API KEY --------

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
else:
    st.warning("GEMINI_API_KEY is not set. Set it in your .env file.")

# -------- PDF GENERATOR --------

def create_pdf(report_text):
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer)

    pdf.drawString(50, 800, "EduAccess AI - Accessibility Report")

    lines = report_text.split("\n")
    y = 780

    for line in lines:
        pdf.drawString(50, y, line[:100])
        y -= 15

        if y < 50:
            pdf.showPage()
            y = 800

    pdf.save()
    buffer.seek(0)

    return buffer

# -------- SIDEBAR --------

st.sidebar.title("⚙️ EduAccess AI Dashboard")
st.sidebar.markdown("Upload and analyze school accessibility in real-time.")
st.sidebar.markdown("---")
st.sidebar.info("Built for inclusive education & disability access auditing.")

# -------- HEADER --------

st.markdown("""
# 🏫 EduAccess AI

### AI-powered Accessibility Intelligence for Schools & Universities

---
""")

# -------- FILE UPLOAD --------

uploaded_file = st.file_uploader(
    "Upload a photo of a school environment",
    type=["jpg", "jpeg", "png"]
)

# -------- MAIN LOGIC --------

if uploaded_file:
    image = Image.open(uploaded_file)

    st.image(
        image,
        caption="Uploaded Image",
        use_container_width=True
    )

    st.divider()

    with st.spinner("Analyzing accessibility..."):
        model = genai.GenerativeModel("models/gemini-2.5-flash")

        prompt = """
You are an accessibility expert.

Analyze this image of a school environment.

Return STRICTLY in this format:

SCORE: <number>

ISSUES:

* ...

POSITIVE FEATURES:

* ...

RECOMMENDATIONS:

* ...

REASONING: <short explanation>
"""

        response = model.generate_content([prompt, image])
        text = response.text

        # -------- TEXT TO SPEECH --------
        tts = gTTS(text)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            tts.save(fp.name)
            with open(fp.name, "rb") as audio_file:
                audio_bytes = audio_file.read()

        try:
            os.remove(fp.name)
        except OSError:
            pass

        # -------- PDF --------
        pdf_file = create_pdf(text)

        # -------- SCORE --------
        score_match = re.search(r"SCORE:\s*(\d{1,3})", text)
        score = int(score_match.group(1)) if score_match else 0

    # -------- AUDIO --------
    st.subheader("🔊 Audio Report")
    st.audio(audio_bytes, format="audio/mp3")

    # -------- METRICS --------
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Accessibility Score", f"{score}/100")

    with col2:
        if score <= 40:
            st.metric("Status", "Poor 🔴")
        elif score <= 70:
            st.metric("Status", "Moderate 🟡")
        else:
            st.metric("Status", "Good 🟢")

    with col3:
        st.metric("Model", "Gemini AI")

    st.markdown("---")
    st.subheader("📊 Accessibility Intelligence Report")

    left, right = st.columns([1, 1])

    # -------- LEFT PANEL --------
    with left:
        st.subheader("🧠 AI Analysis")

        sections = {
            "Issues": "ISSUES:",
            "Positive Features": "POSITIVE FEATURES:",
            "Recommendations": "RECOMMENDATIONS:",
            "Reasoning": "REASONING:"
        }

        for title, keyword in sections.items():
            if keyword in text:
                part = text.split(keyword)[1]
                next_sections = list(sections.values())
                idx = list(sections.keys()).index(title)

                if idx + 1 < len(next_sections):
                    next_key = next_sections[idx + 1]
                    if next_key in part:
                        part = part.split(next_key)[0]

                st.markdown(f"### {title}")
                st.write(part.strip())

        st.info(
            "📌 This tool helps schools identify "
            "accessibility barriers for students "
            "with disabilities and supports "
            "inclusive education planning."
        )

    # -------- RIGHT PANEL --------
    with right:
        st.subheader("📌 Summary Insights")

        if score <= 40:
            st.error("High accessibility barriers detected")
            st.write("- Likely missing ramps or accessibility paths")
            st.write("- Not wheelchair friendly")
        elif score <= 70:
            st.warning("Partial accessibility support")
            st.write("- Some features exist but incomplete")
            st.write("- Needs structural improvements")
        else:
            st.success("Well-designed accessible environment")
            st.write("- Good mobility access")
            st.write("- Inclusive infrastructure detected")

        st.download_button(
            label="📄 Download Report",
            data=pdf_file,
            file_name="EduAccess_report.pdf",
            mime="application/pdf"
        )
else:
    st.info("Upload an image to analyze accessibility and generate a report.")
