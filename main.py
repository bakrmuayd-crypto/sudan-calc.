import streamlit as st
import pandas as pd
import plotly.express as px
import requests

# 1. إعدادات الصفحة وجلب أسعار الصرف الحية
st.set_page_config(page_title="AI Financial Consultant Pro", page_icon="🏦", layout="wide")

def get_exchange_rates():
    try:
        url = "https://api.exchangerate-api.com/v4/latest/USD"
        response = requests.get(url)
        return response.json()['rates']
    except:
        return {"SDG": 600.0, "SAR": 3.75, "KES": 130.0, "AED": 3.67, "UGX": 3800.0}

rates = get_exchange_rates()

# 2. اللغات
with st.sidebar:
    lang = st.radio("Language / اللغة:", ["العربية", "English"])
    st.success("Live Rates Active" if lang == "English" else "تحديث العملات مباشر")

texts = {
    "العربية": {
        "title": "🏦 المحاسب المالي الذكي (نسخة API)",
        "salary": "الراتب الأساسي:", "allow": "البدلات:", "exp": "المصاريف:",
        "net": "صافي الراتب", "rem": "المتبقي للادخار", "sdg": "بالجنيه السوداني:",
        "ai": "💡 المستشار الذكي:", "export": "📥 تصدير التقرير"
    },
    "English": {
        "title": "🏦 Smart AI Accountant (API Edition)",
        "salary": "Basic Salary:", "allow": "Allowances:", "exp": "Expenses:",
        "net": "Net Salary", "rem": "Remaining", "sdg": "In SDG:",
        "ai": "💡 AI Advisor:", "export": "📥 Export Report"
    }
}
T = texts[lang]

# 3. قاعدة البيانات والدول
country_data = {
    "Saudi Arabia 🇸🇦": {"tax": 0.0, "ins": 0.09, "curr": "SAR"},
    "UAE 🇦🇪": {"tax": 0.0, "ins": 0.02, "curr": "AED"},
    "Kenya 🇰🇪": {"tax": 0.30, "ins": 0.06, "curr": "KES"},
    "Sudan 🇸🇩": {"tax": 0.05, "ins": 0.08, "curr": "SDG"}
}

st.title(T["title"])
selected_country = st.selectbox("Country", list(country_data.keys()))
c_info = country_data[selected_country]

# إدخال البيانات
col1, col2 = st.columns(2)
with col1:
    basic = st.number_input(T["salary"], value=5000)
    allow = st.number_input(T["allow"], value=1000)
    expenses = st.number_input(T["exp"], value=2000)

# الحسابات
total = basic + allow
tax_val = total * c_info["tax"]
ins_val = total * c_info["ins"]
net_val = total - (tax_val + ins_val)
remaining = net_val - expenses
current_rate = rates['SDG'] / rates[c_info['curr']]

with col2:
    plot_df = pd.DataFrame({"Item": [T["net"], "Tax", "Ins"], "Val": [net_val, tax_val, ins_val]})
    st.plotly_chart(px.pie(plot_df, values='Val', names='Item', hole=0.5))

# النتائج
st.divider()
st.metric(T["net"], f"{net_val:,.2f} {c_info['curr']}")
st.metric(T["rem"], f"{remaining:,.2f} {c_info['curr']}")
if selected_country != "Sudan 🇸🇩":
    st.metric(T["sdg"], f"{(net_val * current_rate):,.0f} SDG")

# المستشار الذكي
st.info(T["ai"])
if net_val > 0:
    advice = "✅ Savings Good" if (remaining/net_val)>0.2 else "⚠️ Increase Savings"
    st.success(advice if lang=="English" else ("✅ وضع ادخار جيد" if (remaining/net_val)>0.2 else "⚠️ حاول زيادة الادخار"))

# --- 4. ميزة التصدير (الميزة التي لم تظهر) ---
st.divider()
st.subheader(T["export"])
report_df = pd.DataFrame({
    "Description": ["Net Salary", "Remaining", "Exchange Rate"],
    "Value": [f"{net_val:.2f}", f"{remaining:.2f}", f"{current_rate:.2f}"]
})
csv = report_df.to_csv(index=False).encode('utf-8-sig')
st.download_button(label="⬇️ Download CSV", data=csv, file_name="Financial_Report.csv", mime="text/csv")
