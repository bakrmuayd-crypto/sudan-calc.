import streamlit as st
import pandas as pd
import plotly.express as px
import requests

# 1. إعدادات الصفحة والاتصال بأسعار الصرف
st.set_page_config(page_title="AI Financial Consultant Pro", page_icon="🏦", layout="wide")

def get_exchange_rates():
    try:
        # جلب أسعار الصرف الحية
        url = "https://api.exchangerate-api.com/v4/latest/USD"
        response = requests.get(url)
        return response.json()['rates']
    except:
        # قيم احتياطية في حال تعطل الإنترنت
        return {"SDG": 600.0, "SAR": 3.75, "KES": 130.0, "AED": 3.67, "UGX": 3800.0}

rates = get_exchange_rates()

# 2. نظام إدارة اللغات
with st.sidebar:
    st.header("⚙️ Settings / الإعدادات")
    lang = st.radio("Language / اللغة:", ["العربية", "English"])
    st.divider()
    st.success("Live Rates Active / تحديث العملات مباشر" if lang == "English" else "تحديث العملات مفعل تلقائياً")

texts = {
    "العربية": {
        "title": "🏦 منظومة المحاسب المالي الدولي الذكي",
        "entry": "📝 إدخال البيانات",
        "country": "اختر دولة الإقامة:",
        "salary": "الراتب الأساسي:",
        "allowance": "إجمالي البدلات:",
        "expenses": "تقدير المصاريف الشهرية:",
        "analytics": "📊 التحليل البياني",
        "net": "صافي الراتب", "rem": "المتبقي للادخار", "sdg": "بالجنيه السوداني:",
        "ai": "💡 تحليل المستشار المالي الذكي:",
        "export": "📥 تصدير التقرير المالي"
    },
    "English": {
        "title": "🏦 AI Global Financial Consultant",
        "entry": "📝 Data Entry",
        "country": "Select Country:",
        "salary": "Basic Salary:",
        "allowance": "Allowances:",
        "expenses": "Monthly Expenses:",
        "analytics": "📊 Analytics",
        "net": "Net Salary", "rem": "Remaining", "sdg": "In SDG:",
        "ai": "💡 AI Financial Analysis:",
        "export": "📥 Export Report"
    }
}
T = texts[lang]

# 3. قاعدة البيانات الضريبية
country_data = {
    "Saudi Arabia 🇸🇦": {"tax": 0.0, "ins": 0.09, "curr": "SAR"},
    "UAE 🇦🇪": {"tax": 0.0, "ins": 0.02, "curr": "AED"},
    "Kenya 🇰🇪": {"tax": 0.30, "ins": 0.06, "curr": "KES"},
    "Uganda 🇺🇬": {"tax": 0.30, "ins": 0.05, "curr": "UGX"},
    "Sudan 🇸🇩": {"tax": 0.05, "ins": 0.08, "curr": "SDG"}
}

st.title(T["title"])

# 4. واجهة التطبيق
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader(T["entry"])
    selected_country = st.selectbox(T["country"], list(country_data.keys()))
    basic = st.number_input(T["salary"], min_value=0, value=5000)
    allow = st.number_input(T["allowance"], min_value=0, value=1000)
    expenses = st.number_input(T["expenses"], min_value=0, value=2000)
    
    c_info = country_data[selected_country]
    total_income = basic + allow
    tax_val = total_income * c_info["tax"]
    ins_val = total_income * c_info["ins"]
    net_val = total_income - (tax_val + ins_val)
    remaining = net_val - expenses
    
    current_rate = rates['SDG'] / rates[c_info['curr']]
    st.write(f"Exchange Rate: **{current_rate:,.2f}** SDG/{c_info['curr']}")

with col2:
    st.subheader(T["analytics"])
    plot_df = pd.DataFrame({"Item": [T["net"], "Tax", "Insurance"], "Val": [net_val, tax_val, ins_val]})
    fig = px.pie(plot_df, values='Val', names='Item', hole=0.5)
    st.plotly_chart(fig, use_container_width=True)

# 5. النتائج والمستشار الذكي
st.divider()
r1, r2, r3 = st.columns(3)
r1.metric(T["net"], f"{net_val:,.2f} {c_info['curr']}")
r2.metric(T["rem"], f"{remaining:,.2f} {c_info['curr']}")
if selected_country != "Sudan 🇸🇩":
    r3.metric(T["sdg"], f"{(net_val * current_rate):,.0f} SDG")

st.info(T["ai"])
if net_val > 0:
    savings_ratio = (remaining / net_val) * 100
    if remaining < 0:
        advice = "⚠️ Expenses exceed net income!" if lang=="English" else "⚠️ مصاريفك أعلى من دخلك!"
    else:
        advice = f"✅ Saving {savings_ratio:.1f}% of income." if lang=="English" else f"✅ تدخر {savings_ratio:.1f}% من دخلك."
    st.success(advice)

# 6. ميزة التصدير (الميزة الجديدة)
st.subheader(T["export"])
report_df = pd.DataFrame({
    "Description": ["Net Salary", "Remaining", "Exchange Rate to SDG"],
    "Value": [f"{net_val:.2f}", f"{remaining:.2f}", f"{current_rate:.2f}"]
})
csv = report_df.to_csv(index=False).encode('utf-8-sig')
st.download_button(label="⬇️ Download CSV Report", data=csv, file_name="Report.csv", mime="text/csv")
