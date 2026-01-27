import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="AI Accountant", page_icon="🤖", layout="wide")

# --- تبديل اللغة ---
with st.sidebar:
    lang = st.radio("Language / اللغة:", ["العربية", "English"])
    st.divider()
    st.info("AI Financial Advisor is active / المستشار الذكي نشط" if lang == "English" else "المستشار المالي الذكي نشط الآن")

# إعداد النصوص
texts = {
    "العربية": {"title": "🤖 المحاسب الذكي المدعوم بالذكاء الاصطناعي", "ai_advice": "💡 نصيحة المستشار الذكي:"},
    "English": {"title": "🤖 AI-Powered Smart Accountant", "ai_advice": "💡 AI Financial Advice:"}
}
T = texts[lang]
st.title(T["title"])

# (هنا نضع نفس كود اختيار الدول والحسابات السابق v3.5)
# ... [نفترض وجود متغيرات net_val و tax_val من الكود السابق] ...

# --- ميزة الذكاء الاصطناعي (Logic-Based AI) ---
st.subheader(T["ai_advice"])

if net_val > 0:
    # تحليل ذكي بناءً على نسبة الضرائب والاستقطاعات
    tax_ratio = (tax_val / total) * 100 if total > 0 else 0
    
    if lang == "العربية":
        if tax_ratio > 20:
            advice = f"تنبيه: نسبة الضرائب عالية ({tax_ratio:.1f}%)، ننصحك بمراجعة الحوافز الضريبية في {selected_country}."
        elif net_val < (total * 0.7):
            advice = "تنبيه مالي: الاستقطاعات تتجاوز 30% من دخلك. يفضل إعادة جدولة ميزانيتك الشهرية."
        else:
            advice = "وضعك المالي ممتاز! صافي راتبك يتجاوز 80% من إجمالي الدخل. وقت رائع للادخار."
    else:
        if tax_ratio > 20:
            advice = f"Alert: High tax rate ({tax_ratio:.1f}%). Check tax relief options in {selected_country}."
        elif net_val < (total * 0.7):
            advice = "Financial Alert: Deductions exceed 30%. Consider restructuring your monthly budget."
        else:
            advice = "Great financial health! Your net income is above 80%. Good time for savings."
            
    st.success(advice)
