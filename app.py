import streamlit as st
import google.generativeai as genai
import fitz  # PyMuPDF
import json

# 1. UI Setup
st.set_page_config(page_title="SustAInability Oracle", layout="wide")
st.title("🍃 SustAInability Oracle | Interactive GenAI Audit")

# 2. Sidebar for Configuration
st.sidebar.header("Audit Settings")
api_key = st.sidebar.text_input("Gemini API Key", type="password")
company_name = st.sidebar.text_input("Company Name", placeholder="e.g. ExxonMobil")
state = st.sidebar.selectbox("Jurisdiction", ["California", "New York", "Texas"])

# 3. File Upload
uploaded_file = st.file_uploader("Upload Sustainability Report (PDF)", type="pdf")

if st.button("RUN LIVE AI AUDIT"):
    if not api_key or not uploaded_file or not company_name:
        st.error("Please provide an API Key, Company Name, and PDF file.")
    else:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash-latest') # Using the latest stable model

        # 4. Extract Text
        with st.spinner("Reading PDF..."):
            doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
            context = "".join([page.get_text() for page in doc])[:60000]

        # 5. The GenAI Prompt (Your "Secret Sauce")
        prompt = f"""
        You are a Senior ESG Compliance Auditor. Analyze the text for {company_name}.
        Return ONLY a JSON object:
        {{
          "state": {{"score": 0-100, "conclusion": "str", "recommend": "str", "red": [], "green": []}},
          "gri": {{"score": 0-100, "conclusion": "str", "recommend": "str", "red": [], "green": []}},
          "nz": {{"score": 0-100, "conclusion": "str", "recommend": "str", "red": [], "green": []}}
        }}
        TEXT: {context}
        """

        # 6. Run AI and Display
        with st.spinner("AI Auditor is thinking..."):
            response = model.generate_content(prompt)
            try:
                # Clean and Parse JSON
                res_text = response.text.replace('```json', '').replace('```', '').strip()
                data = json.loads(res_text)

                # DISPLAY DASHBOARD
                col1, col2, col3 = st.columns(3)
                col1.metric("State Score", f"{data['state']['score']}/100")
                col2.metric("GRI Score", f"{data['gri']['score']}/100")
                col3.metric("Net Zero Score", f"{data['nz']['score']}/100")

                st.subheader(f"Oracle Conclusion for {company_name}")
                st.info(data['state']['conclusion'])

                c1, c2 = st.columns(2)
                with c1:
                    st.error("⊗ Red Flags")
                    for item in data['state']['red']: st.write(f"- {item}")
                with c2:
                    st.success("⊙ Green Zone")
                    for item in data['state']['green']: st.write(f"- {item}")

            except Exception as e:
                st.error(f"Failed to parse AI output. Try again. Error: {e}")
