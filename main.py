import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="المحاسب الذكي v2.0", page_icon="📊", layout="wide")

st.title("🇸🇩 منظومة المحاسب الذكي - الإصدار المطور")

# تقسيم الصفحة لأعمدة
col_input, col_chart = st.columns([1, 1])

with col_input:
    st.subheader("📝 مدخلات الراتب")
    country = st.selectbox("اختر الدولة:", ["السودان 🇸🇩", "السعودية 🇸🇦", "الإمارات 🇦🇪"])
    basic = st.number_input("الراتب الأساسي:", min_value=0, value=5000)
    allowance = st.number_input("البدلات (سكن، ترحيل، إلخ):", min_value=0, value=1000)
    
    total_gross = basic + allowance

# منطق الحساب المطور
settings = {
    "السودان 🇸🇩": {"tax": 0.05, "ins": 0.08, "curr": "SDG"},
    "السعودية 🇸🇦": {"tax": 0.0, "ins": 0.09, "curr": "SAR"},
    "الإمارات 🇦🇪": {"tax": 0.0, "ins": 0.02, "curr": "AED"}
}

tax = total_gross * settings[country]["tax"]
ins = total_gross * settings[country]["ins"]
net = total_gross - (tax + ins)

with col_chart:
    st.subheader("📊 التحليل المالي")
    df = pd.DataFrame({
        "البند": ["الصافي", "الضرائب", "التأمينات"],
        "المبلغ": [net, tax, ins]
    })
    fig = px.pie(df, values='المبلغ', names='البند', hole=0.5, 
                 color_discrete_sequence=px.colors.sequential.RdBu)
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.metric(label=f"إجمالي الراتب الصافي ({settings[country]['curr']})", value=f"{net:,.2f}")
