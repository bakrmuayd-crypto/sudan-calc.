import streamlit as st
import pandas as pd
import plotly.express as px
import requests

# 1. إعدادات المنصة المتقدمة
st.set_page_config(page_title="Global Smart Accountant Pro", page_icon="🌍", layout="wide")

# جلب أسعار الصرف الحية (API)
@st.cache_data(ttl=3600) # تحديث كل ساعة لتوفير الأداء
def get_live_rates():
    try:
        url = "https://api.exchangerate-api.com/v4/latest/USD"
        return requests.get(url).json()['rates']
    except:
        return {"SDG": 600.0, "SAR": 3.75, "AED": 3.67, "QAR": 3.64, "EGP": 48.0, "GBP": 0.79, "KES": 130.0}

rates = get_live_rates()

# 2. نظام اللغات وتوسيع الدول
texts = {
    "العربية": {
        "title": "🌍 المحاسب الدولي الذكي - نسخة الجاليات",
        "settings": "⚙️ الإعدادات والحساب",
        "entry": "📝 البيانات المالية",
        "ai_analysis": "💡 المستشار المالي الذكي:",
        "export": "📥 تصدير البيانات",
        "save": "👤 حفظ البيانات سحابياً (قريباً)",
        "net": "صافي الراتب", "rem": "الادخار المتوقع", "sdg": "بالجنيه السوداني:"
    },
    "English": {
        "title": "🌍 Global Smart Accountant - Expats Edition",
        "settings": "⚙️ Settings & Account",
        "entry": "📝 Financial Data",
        "ai_analysis": "💡 AI Financial Advisor:",
        "export": "📥 Export Data",
        "save": "👤 Save to Cloud (Coming Soon)",
        "net": "Net Salary", "rem": "Expected Savings", "sdg": "In SDG:"
    }
}

with st.sidebar:
    lang = st.radio("Language / اللغة", ["العربية", "English"])
    T = texts[lang]
    st.divider()
    st.subheader(T["save"])
    st.info("Feature in progress for registered users / الميزة قيد التطوير للمشتركين" if lang=="English" else "الميزة قيد التطوير للمستخدمين المسجلين")

# 3. قاعدة بيانات الدول الموسعة (ذكاء التواجد)
country_data = {
    "Saudi Arabia 🇸🇦": {"tax": 0.0, "ins": 0.09, "curr": "SAR"},
    "UAE 🇦🇪": {"tax": 0.0, "ins": 0.02, "curr": "AED"},
    "Qatar 🇶🇦": {"tax": 0.0, "ins": 0.05, "curr": "QAR"},
    "Egypt 🇪🇬": {"tax": 0.20, "ins": 0.11, "curr": "EGP"},
    "UK 🇬🇧": {"tax": 0.20, "ins": 0.12, "curr": "GBP"},
    "Kenya 🇰🇪": {"tax": 0.30, "ins": 0.06, "curr": "KES"},
    "Sudan 🇸🇩": {"tax": 0.05, "ins": 0.08, "curr": "SDG"}
}

st.title(T["title"])

# 4. معالجة البيانات والحسابات
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader(T["entry"])
    selected_country = st.selectbox("Select Country / اختر الدولة", list(country_data.keys()))
    c_info = country_data[selected_country]
    
    basic = st.number_input("Basic Salary / الراتب الأساسي", min_value=0, value=5000)
    allowance = st.number_input("Allowances / البدلات", min_value=0, value=1000)
    expenses = st.number_input("Expenses / المصاريف الشهرية", min_value=0, value=2500)
    
    # الحسابات التقنية
    total = basic + allowance
    tax_amt = total * c_info["tax"]
    ins_amt = total * c_info["ins"]
    net_val = total - (tax_amt + ins_amt)
    remaining = net_val - expenses
    
    # تحويل العملة التلقائي
    exchange_to_sdg = rates['SDG'] / rates[c_info['curr']]

with col2:
    st.subheader("📊 Analytics / التحليل")
    plot_df = pd.DataFrame({
        "Category": [T["net"], "Taxes", "Insurance"],
        "Value": [net_val, tax_amt, ins_amt]
    })
    fig = px.pie(plot_df, values='Value', names='Category', hole=0.5, color_discrete_sequence=px.colors.sequential.RdBu)
    st.plotly_chart(fig, use_container_width=True)

# 5. عرض النتائج والمستشار الذكي
st.divider()
res1, res2, res3 = st.columns(3)
res1.metric(T["net"], f"{net_val:,.2f} {c_info['curr']}")
res2.metric(T["rem"], f"{remaining:,.2f} {c_info['curr']}")
if selected_country != "Sudan 🇸🇩":
    res3.metric(T["sdg"], f"{(net_val * exchange_to_sdg):,.0f} SDG")

st.info(T["ai_analysis"])
if net_val > 0:
    savings_ratio = (remaining / net_val) * 100
    if remaining < 0:
        msg = "⚠️ Critical: Deficit budget!" if lang=="English" else "⚠️ خطر: مصاريفك أعلى من دخلك!"
        st.error(msg)
    else:
        msg = f"✅ Saving {savings_ratio:.1f}% of income." if lang=="English" else f"✅ أنت تدخر {savings_ratio:.1f}% من صافي دخلك."
        st.success(msg)

# 6. تصدير التقارير (الميزة الاحترافية)
st.subheader(T["export"])
report_df = pd.DataFrame({
    "Field": ["Country", "Net Salary", "Remaining", "SDG Value"],
    "Data": [selected_country, f"{net_val:.2f}", f"{remaining:.2f}", f"{(net_val * exchange_to_sdg):,.0f}"]
})
csv_data = report_df.to_csv(index=False).encode('utf-8-sig')
st.download_button(label="⬇️ Download Full Report (CSV)", data=csv_data, file_name=f"Financial_Report_{selected_country}.csv", mime="text/csv")
