import streamlit as st
import requests
import json
import re

# ── PAGE CONFIG ─────────────────────────────
st.set_page_config(
    page_title="AI Debug Copilot",
    page_icon="🐛",
    layout="wide",
)

# ── SESSION STATE ──────────────────────────
if "result" not in st.session_state:
    st.session_state.result = None

# ── AI FUNCTION ───────────────
def analyze_code(code, error, language):
    error_context = f"\nError message:\n{error}" if error.strip() else ""

    prompt = f"""
You are an expert programming debugger.

Analyze the following {language} code:

{code}

{error_context}

STRICT RULES:
- Respond ONLY in JSON
- Do NOT include any explanation outside JSON
- "fix" MUST contain ONLY corrected code (no explanation)
- "fix" must be clean and runnable
- Do NOT describe the fix, ONLY provide code

FORMAT:
{{
  "error_line": "line number or code snippet",
  "explanation": "clear explanation",
  "hint": "short hint",
  "fix": "corrected full code only"
}}
"""

    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": "Bearer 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",
        "Content-Type": "application/json"
    }

    data = {
        "model": "openrouter/auto",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    try:
        response = requests.post(url, headers=headers, json=data)
        result = response.json()

        if "error" in result:
            return {
                "error_line": "",
                "explanation": result["error"].get("message", "API error"),
                "hint": "Check API key or usage limit.",
                "fix": ""
            }

        raw = result["choices"][0]["message"]["content"]
        raw = raw.replace("```", "")

        match = re.search(r'\{.*?\}', raw, re.DOTALL)

        if match:
            try:
                return json.loads(match.group(0))
            except:
                pass

        return {
            "error_line": "",
            "explanation": raw,
            "hint": "Try again",
            "fix": ""
        }

    except Exception as e:
        return {
            "error_line": "",
            "explanation": str(e),
            "hint": "Check internet or API key",
            "fix": ""
        }

# ── UI ─────────────────────────────────────
st.title("🧑🏻‍💻 AI Debug Copilot")

col1, col2 = st.columns([2, 1])

with col1:
    code_input = st.text_area("Paste your code", height=300)

with col2:
    language = st.selectbox(
        "Language",
        ["Python", "JavaScript", "Java", "C++", "C", "Other"]
    )

    error_input = st.text_area("Error (optional)")

    analyze_btn = st.button("Analyze")

# ── ANALYZE ────────────────────────────────
if analyze_btn:
    if not code_input.strip():
        st.warning("⚠️ Paste code first.")
    else:
        with st.spinner("Analyzing..."):
            st.session_state.result = analyze_code(code_input, error_input, language)

# ── RESULTS ────────────────────────────────
if st.session_state.result:
    r = st.session_state.result

    st.subheader("🔴 Error Line")
    st.code(r.get("error_line", "Not found"))

    st.subheader("💡 Explanation")
    st.write(r.get("explanation", "Not available"))

    st.subheader("🧭 Hint")
    st.write(r.get("hint", "Not available"))

    with st.expander("✅ Show Fix"):
        fix_code = r.get("fix", "")

        if "print" in fix_code or "def" in fix_code or "=" in fix_code:
            st.code(fix_code)
        else:
            st.code("Fix not properly generated. Try again.")

# ── FOOTER ────────────────────────────────
st.markdown("---")
st.caption("AI Debug Copilot (OpenRouter Deployment)")