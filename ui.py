import streamlit as st
import requests
import json

# ────────────────────── PAGE CONFIG ──────────────────────
st.set_page_config(page_title="CV Genius", page_icon="✨", layout="centered")

# ────────────────────── CUSTOM CSS (makes it sexy) ──────────────────────
st.markdown("""
<style>
    .main { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 2rem 0; }
    .block { background: white; padding: 3rem; border-radius: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.2); }
    .title { font-size: 3.5rem; font-weight: 800; color: #2d1b69; text-align: center; margin-bottom: 0.5rem; }
    .subtitle { font-size: 1.3rem; color: #555; text-align: center; margin-bottom: 3rem; }
    .score-box { background: linear-gradient(45deg, #4facfe, #00f2fe); color: white; padding: 1.5rem; border-radius: 15px; text-align: center; font-size: 2rem; font-weight: bold; }
    .metric { font-size: 1.2rem; font-weight: bold; color: #333; }
    footer { text-align: center; margin-top: 4rem; color: white; opacity: 0.8; }
</style>
""", unsafe_allow_html=True)

# ────────────────────── MAIN UI ──────────────────────
st.markdown("<div class='main'>", unsafe_allow_html=True)

col1, col2, col3 = st.columns([1,2,1])
with col2:
    st.markdown("<h1 class='title'>CV Genius</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Upload your CV → Get AI-powered analysis & score in seconds</p>", unsafe_allow_html=True)

st.markdown("<div class='block'>", unsafe_allow_html=True)

col1, col2 = st.columns([1, 2])
with col1:
    st.image("https://img.icons8.com/clouds/200/resume.png", width=180)
with col2:
    st.subheader("Just drop your CV below")
    uploaded_file = st.file_uploader(
        "Supports PDF, DOCX, TXT",
        type=["pdf", "docx", "txt"],
        help="Your file is processed securely and deleted immediately"
    )

API_URL = "http://localhost:8000/api/parse-cv"

if uploaded_file:
    with st.spinner("AI is reading and scoring your CV..."):
        files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
        try:
            res = requests.post(API_URL, files=files, timeout=60)
            data = res.json()
        except:
            st.error("Cannot connect to backend. Is FastAPI running on port 8000?")
            st.stop()

    if data.get("success"):
        result = data["data"]
        score = data["score"]

        st.success("Parsed Successfully!")
        st.balloons()

        # BIG SCORE
        st.markdown(f"<div class='score-box'>Total Score: {score.get('total', 0)} / 100</div>", unsafe_allow_html=True)

        st.markdown("### Detailed Breakdown")
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Extracted Info")
            st.json({
                "Name": result.get("name", "N/A"),
                "Email": result.get("email", "N/A"),
                "Phone": result.get("phone", "N/A"),
                "Years of Experience": result.get("total_experience", "N/A"),
                "Top Skills": ", ".join(result.get("skills", [])[:8])
            }, expanded=False)

        with col2:
            st.markdown("#### Score Details")
            for key, value in score.items():
                if key != "total":
                    st.markdown(f"<div class='metric'>{key.replace('_', ' ').title()}</div>", unsafe_allow_html=True)
                    st.progress(value / 100)
                    st.write(f"**{value}/100**")

        st.download_button("Download JSON Result", data=json.dumps(data, indent=2), file_name="cv_result.json")
    else:
        st.error("Parsing failed: " + data.get("error", "Unknown error"))

st.markdown("</div>", unsafe_allow_html=True)
st.markdown("footer Made with ❤️ for job hunters | Powered by AI", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)