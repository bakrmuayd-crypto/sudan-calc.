import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="المحاسب الدولي v3.0", page_icon="🌍", layout="wide")

st.title("🌍 منظومة المحاسب الذكي الدولية")
st.markdown("### حساب الرواتب، الضرائب، وتحويل العملات (أفريقيا والوطن العربي)")

# --- الإعدادات الجانبية ---
with st.sidebar:
    st.header("⚙️ إعدادات العملة")
    sdg_rate = st.number_input("سعر صرف العملة المحلية مقابل الجنيه السوداني:", value=450.0)
    st.info("هذا السعر يستخدم لتحويل الصافي للجنيه السوداني لدعم المغتربين.")

# --- قاعدة بيانات الدول (الضرائب والعملات) ---
country_data = {
    "السعودية 🇸🇦": {"tax": 0.0, "ins": 0.09, "curr": "SAR"},
    "الإمارات 🇦🇪": {"tax": 0.0, "ins": 0.02, "curr": "AED"},
    "قطر 🇶🇦": {"tax": 0.0, "ins": 0.05, "curr": "QAR"},
    "مصر 🇪🇬": {"tax": 0.15, "ins": 0.11, "curr": "EGP"},
    "كينيا 🇰🇪": {"tax": 0.30, "ins": 0.06, "curr": "KES"},
    "أوغندا 🇺🇬": {"tax": 0.30, "ins": 0.05, "curr": "UGX"},
    "السودان 🇸🇩": {"tax": 0.05, "ins": 0.08, "curr": "SDG"}
}

col_input, col_chart = st.columns([1, 1])

with col_input:
    st.subheader("📝 تفاصيل الدخل")
    selected_country = st.selectbox("اختر الدولة المقيم بها:", list(country_data.keys()))
    basic_salary = st.number_input(f"الراتب الأساسي ({country_data[selected_country]['curr']}):", min_value=0, value=100000 if "🇺🇬" in selected_country else 5000)
    allowances = st.number_input("إجمالي البدلات:", min_value=0, value=1000)
    
    total_gross = basic_salary + allowances

# --- المحرك الحسابي ---
tax_rate = country_data[selected_country]["tax"]
ins_rate = country_data[selected_country]["ins"]
currency = country_data[selected_country]["curr"]

tax_amount = total_gross * tax_rate
ins_amount = total_gross * ins_rate
net_salary = total_gross - (tax_amount + ins_amount)
net_in_sdg = net_salary * sdg_rate if selected_country != "السودان 🇸🇩" else net_salary

with col_chart:
    st.subheader("📊 التوزيع المالي")
    plot_df = pd.DataFrame({
        "البند": ["صافي الراتب", "الضرائب", "التأمينات"],
        "القيمة": [net_salary, tax_amount, ins_amount]
    })
    fig = px.pie(plot_df, values='القيمة', names='البند', hole=0.5,
                 color_discrete_sequence=px.colors.qualitative.Pastel)
    st.plotly_chart(fig, use_container_width=True)

# --- عرض النتائج النهائية ---
st.divider()
m1, m2, m3 = st.columns(3)
m1.metric(f"الصافي بالعملة المحلية ({currency})", f"{net_salary:,.2f}")
if selected_country != "السودان 🇸🇩":
    m2.metric("القيمة بالجنيه السوداني 🇸🇩", f"{net_in_sdg:,.2f}")
m3.metric("إجمالي الاستقطاعات", f"{(tax_amount + ins_amount):,.2f}")

st.caption(f"ملاحظة: تم حساب الضرائب وفقاً للنسب التقديرية لدولة {selected_country}.")
