import streamlit as st
import pandas as pd
import plotly.express as px

# 1. إعدادات الصفحة
st.set_page_config(page_title="المحاسب الذكي الدولي", page_icon="💰")

st.title("🇸🇩 منظومة المحاسب الذكي للمغتربين")
st.write("حساب الرواتب والضرائب للسودان ودول الخليج")

# 2. إعدادات الدول والعملات
data_settings = {
    "السودان 🇸🇩": {"currency": "SDG", "tax": 0.05, "insurance": 0.08},
    "السعودية 🇸🇦": {"currency": "SAR", "tax": 0.0, "insurance": 0.09},
    "الإمارات 🇦🇪": {"currency": "AED", "tax": 0.0, "insurance": 0.02}
}

# 3. مدخلات المستخدم
country = st.selectbox("اختر الدولة:", list(data_settings.keys()))
salary = st.number_input(f"الراتب الأساسي ({data_settings[country]['currency']}):", min_value=0, value=5000)

# 4. العمليات الحسابية
current_tax_rate = data_settings[country]['tax']
current_ins_rate = data_settings[country]['insurance']

tax_amount = salary * current_tax_rate
ins_amount = salary * current_ins_rate
net_salary = salary - (tax_amount + ins_amount)

# 5. عرض النتائج
st.divider()
col1, col2, col3 = st.columns(3)
col1.metric("الصافي", f"{net_salary:,} {data_settings[country]['currency']}")
col2.metric("الضرائب", f"{tax_amount:,}")
col3.metric("التأمينات", f"{ins_amount:,}")

# 6. الرسم البياني
df = pd.DataFrame({
    "الفئة": ["الصافي", "الضرائب", "التأمينات"],
    "المبلغ": [net_salary, tax_amount, ins_amount]
})
fig = px.pie(df, values='المبلغ', names='الفئة', hole=0.4, 
             title=f"تحليل الراتب في {country}")
st.plotly_chart(fig)

if st.button("إطلاق بالونات النجاح! 🎈"):
    st.balloons()
