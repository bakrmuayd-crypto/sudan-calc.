import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="AI Global Accountant", page_icon="🤖", layout="wide")

# --- 1. إعدادات اللغة (في الجانب) ---
with st.sidebar:
    lang = st.radio("Language / اللغة:", ["العربية", "English"])
    st.divider()
    sdg_rate = st.number_input("Exchange rate to SDG / سعر الصرف للجنيه:" if lang == "English" else "سعر صرف العملة مقابل الجنيه السوداني:", value=450.0)

# نصوص الواجهة
texts = {
    "العربية": {
        "title": "🤖 المحاسب الذكي المدعوم بالذكاء الاصطناعي",
        "header": "حساب الرواتب والضرائب الدولية",
        "country": "اختر الدولة:",
        "salary": "الراتب الأساسي:",
        "allowance": "البدلات:",
        "net": "الصافي",
        "tax": "الضرائب",
        "ins": "التأمينات",
        "ai_advice": "💡 نصيحة المستشار الذكي:"
    },
    "English": {
        "title": "🤖 AI-Powered Smart Accountant",
        "header": "International Salary & Tax Calculator",
        "country": "Select Country:",
        "salary": "Basic Salary:",
        "allowance": "Allowances:",
        "net": "Net Salary",
        "tax": "Taxes",
        "ins": "Insurance",
        "ai_advice": "💡 AI Financial Advice:"
    }
}
T = texts[lang]

st.title(T["title"])
st.markdown(f"### {T['header']}")

# --- 2. قاعدة البيانات ---
country_data = {
    "Saudi Arabia 🇸🇦": {"tax": 0.0, "ins": 0.09, "curr": "SAR"},
    "UAE 🇦🇪": {"tax": 0.0, "ins": 0.02, "curr": "AED"},
    "Kenya 🇰🇪": {"tax": 0.30, "ins": 0.06, "curr": "KES"},
    "Uganda 🇺🇬": {"tax": 0.30, "ins": 0.05, "curr": "UGX"},
    "Sudan 🇸🇩": {"tax": 0.05, "ins": 0.08, "curr": "SDG"}
}

col_input, col_chart = st.columns([1, 1])

with col_input:
    selected_country = st.selectbox(T["country"], list(country_data.keys()))
    # هنا تم توحيد الأسماء لضمان عدم حدوث NameError
    basic = st.number_input(T["salary"], min_value=0, value=5000)
    allow = st.number_input(T["allowance"], min_value=0, value=1000)
    total = basic + allow

# --- 3. المحرك الحسابي (تحديد القيم قبل استخدامها) ---
c_info = country_data[selected_country]
tax_val = total * c_info["tax"]
ins_val = total * c_info["ins"]
net_val = total - (tax_val + ins_val) # تأكدنا أن net_val تم تعريفه هنا

with col_chart:
    df_plot = pd.DataFrame({"Item": [T["net"], T["tax"], T["ins"]], "Value": [net_val, tax_val, ins_val]})
    fig = px.pie(df_plot, values='Value', names='Item', hole=0.5)
    st.plotly_chart(fig, use_container_width=True)

st.divider()
# عرض النتائج
m1, m2 = st.columns(2)
m1.metric(f"{T['net']} ({c_info['curr']})", f"{net_val:,.2f}")
if selected_country != "Sudan 🇸🇩":
    m2.metric("Value in SDG / القيمة بالجنيه", f"{(net_val * sdg_rate):,.2f}")

# --- 4. المستشار الذكي (AI Advice) ---
st.subheader(T["ai_advice"])
if net_val > 0:
    tax_ratio = (tax_val / total) * 100 if total > 0 else 0
    if lang == "العربية":
        if tax_ratio > 20:
            advice = f"تنبيه: الضرائب مرتفعة ({tax_ratio:.1f}%). راجع قوانين الإعفاء في {selected_country}."
        else:
            advice = "وضع مالي مستقر. ينصح بادخار 20% من الصافي."
    else:
        if tax_ratio > 20:
            advice = f"Alert: Taxes are high ({tax_ratio:.1f}%). Check tax relief in {selected_country}."
        else:
            advice = "Stable financial status. We recommend saving 20% of net."
    st.success(advice)
