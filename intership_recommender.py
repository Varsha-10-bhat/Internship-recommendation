import streamlit as st
import pandas as pd
from rapidfuzz import fuzz

# -----------------------------
# Load CSS file
# -----------------------------
with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# -----------------------------
# Load internship data
# -----------------------------
try:
    df = pd.read_csv("internship.csv")
except FileNotFoundError:
    st.error("❌ internships.csv not found! Please place it in the same folder as this script.")
    st.stop()

# -----------------------------
# Language dictionary
# -----------------------------
translations = {
    "English": {
        "title": "🌟 Internship Recommendation System",
        "name": "Full Name",
        "email": "Email Address",
        "education": "Education",
        "skills": "Skills (comma separated)",
        "sector": "Preferred Sector",
        "city": "Preferred City",
        "recommend": "Get Recommendations",
        "results": "Recommended Internships"
    },
    "Hindi": {
        "title": "🌟 इंटर्नशिप सिफारिश प्रणाली",
        "name": "पूरा नाम",
        "email": "ईमेल पता",
        "education": "शिक्षा",
        "skills": "कौशल (कॉमा से अलग करें)",
        "sector": "पसंदीदा क्षेत्र",
        "city": "पसंदीदा शहर",
        "recommend": "सिफारिश प्राप्त करें",
        "results": "अनुशंसित इंटर्नशिप"
    },
    "Kannada": {
        "title": "🌟 ಇಂಟರ್ನ್‌ಶಿಪ್ ಶಿಫಾರಸು ವ್ಯವಸ್ಥೆ",
        "name": "ಪೂರ್ಣ ಹೆಸರು",
        "email": "ಇಮೇಲ್ ವಿಳಾಸ",
        "education": "ಶಿಕ್ಷಣ",
        "skills": "ಕೌಶಲ್ಯಗಳು (ಅಲ್ಪವಿರಾಮದಿಂದ ಬೇರ್ಪಡಿಸಿ)",
        "sector": "ಆಸಕ್ತ ಕ್ಷೇತ್ರ",
        "city": "ಆಸಕ್ತ ನಗರ",
        "recommend": "ಶಿಫಾರಸುಗಳನ್ನು ಪಡೆಯಿರಿ",
        "results": "ಶಿಫಾರಸು ಮಾಡಿದ ಇಂಟರ್ನ್‌ಶಿಪ್‌ಗಳು"
    }
}

# -----------------------------
# Language Selection
# -----------------------------
lang = st.sidebar.selectbox("🌐 Language", ["English", "Hindi", "Kannada"])
T = translations[lang]

# -----------------------------
# Title
# -----------------------------
st.markdown(f"<h1>{T['title']}</h1>", unsafe_allow_html=True)

# -----------------------------
# User Input Form
# -----------------------------
with st.form("user_form"):
    name = st.text_input(T["name"])
    email = st.text_input(T["email"])
    education = st.text_input(T["education"])
    skills = st.text_input(T["skills"])
    sector = st.selectbox(
        T["sector"],
        options=["", "Web Development", "Data Science", "AI/ML", "Cybersecurity", "Marketing", "Mobile Apps"] + list(df["Sector"].dropna().unique())
    )
    city = st.selectbox(T["city"], options=[""] + list(df["City"].dropna().unique()))
    
    submit = st.form_submit_button(T["recommend"])

# -----------------------------
# Matching Logic
# -----------------------------
def match_internships(skills, sector, city):
    recommendations = []
    user_skills = [s.strip().lower() for s in skills.split(",") if s]

    for _, row in df.iterrows():
        score = 0

        # Skill match
        if isinstance(row["Required Skills"], str):
            for skill in user_skills:
                score += fuzz.partial_ratio(skill, row["Required Skills"].lower()) / len(user_skills)

        # Sector match
        if sector and isinstance(row["Sector"], str):
            if fuzz.partial_ratio(sector.lower(), row["Sector"].lower()) > 70:
                score += 50

        # City match
        if city and isinstance(row["City"], str):
            if fuzz.partial_ratio(city.lower(), row["City"].lower()) > 70:
                score += 50

        if score > 50:
            recommendations.append((score, row))

    recommendations.sort(reverse=True, key=lambda x: x[0])
    return [r[1] for r in recommendations[:5]]

# -----------------------------
# Show Recommendations
# -----------------------------
if submit:
    recs = match_internships(skills, sector, city)
    if not recs:
        st.error("❌ No internships found. Try different skills or location.")
    else:
        st.subheader(T["results"])
        for row in recs:
            st.markdown(f"""
            <div class="internship-card">
                <h2>{row['Internship Title']}</h2>
                <p><b>Organization:</b> {row['Organization']}</p>
                <p><b>Education Requirements:</b> {row['Education Requirements']}</p>
                <p><b>Required Skills:</b> {row['Required Skills']}</p>
                <p><b>Sector:</b> {row['Sector']}</p>
                <p><b>City:</b> {row['City']}</p>
                <p><b>Duration:</b> {row['Duration']}</p>
                <p><b>Stipend:</b> {row['Stipend']}</p>
                <p><b>Mode:</b> {row['Mode']}</p>
                <a href="{row['Official Internship Page']}" target="_blank">Apply Now</a>
            </div>
            """, unsafe_allow_html=True)
