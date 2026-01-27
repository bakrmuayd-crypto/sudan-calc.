from database import init_db, save_record, get_all_records
import streamlit as st
import pandas as pd
import plotly.express as px
import requests

# 1. إعدادات المنصة المتقدمة
st.set_page_config(page_title="Global Smart Accountant Pro", page_icon="🌍", layout="wide")
init_db()
# جلب أسعار الصرف الحية (API)
@st.cache_data(ttl=3600)
def get_live_rates():
    try:
        url = "https://api.exchangerate-api.com/v4/latest/USD"
        return requests.get(url).json()['rates']
    except:
        return {"SDG": 600.0, "SAR": 3.75, "AED": 3.67, "QAR": 3.64, "OMR": 0.38, "EGP": 48.0, "GBP": 0.79, "KES": 130.0}

rates = get_live_rates()

# 2. نظام اللغات
with st.sidebar:
    lang = st.radio("Language / اللغة", ["العربية", "English"])
    st.divider()
    st.subheader("👤 Account (Beta)")
    st.info("Cloud Saving coming soon / حفظ البيانات سحابياً قريباً")

texts = {
    "العربية": {
        "title": "🌍 المحاسب الدولي الذكي - نسخة الجاليات",
        "entry": "📝 البيانات المالية",
        "net": "صافي الراتب", "rem": "الادخار المتوقع", "sdg": "بالجنيه السوداني:",
        "ai": "💡 المستشار الذكي:", "export": "📥 تصدير التقرير"
    },
    "English": {
        "title": "🌍 Global Smart Accountant - Expats Pro",
        "entry": "📝 Financial Data",
        "net": "Net Salary", "rem": "Expected Savings", "sdg": "In SDG:",
        "ai": "💡 AI Advisor:", "export": "📥 Export Report"
    }
}
T = texts[lang]

# 3. قاعدة بيانات الدول الموسعة (تم التأكد من الإضافة)
country_data = {
    "Saudi Arabia 🇸🇦": {"tax": 0.0, "ins": 0.09, "curr": "SAR"},
    "UAE 🇦🇪": {"tax": 0.0, "ins": 0.02, "curr": "AED"},
    "Qatar 🇶🇦": {"tax": 0.0, "ins": 0.05, "curr": "QAR"},
    "Oman 🇴🇲": {"tax": 0.0, "ins": 0.07, "curr": "OMR"},
    "Egypt 🇪🇬": {"tax": 0.15, "ins": 0.11, "curr": "EGP"},
    "UK 🇬🇧": {"tax": 0.20, "ins": 0.12, "curr": "GBP"},
    "Kenya 🇰🇪": {"tax": 0.30, "ins": 0.06, "curr": "KES"},
    "Sudan 🇸🇩": {"tax": 0.05, "ins": 0.08, "curr": "SDG"}
}

st.title(T["title"])

# 4. واجهة الاختيار والحسابات
col1, col2 = st.columns(2)
with col1:
    st.subheader(T["entry"])
    # تأكدنا من وضع كل مفاتيح القائمة هنا
    selected_country = st.selectbox("Select Country / اختر الدولة", list(country_data.keys()))
    c_info = country_data[selected_country]
    
    basic = st.number_input("Salary / الراتب", value=5000)
    allow = st.number_input("Allowances / البدلات", value=1000)
    expenses = st.number_input("Expenses / المصاريف", value=2000)
    
    total = basic + allow
    tax_v = total * c_info["tax"]
    ins_v = total * c_info["ins"]
    net_v = total - (tax_v + ins_v)
    rem_v = net_v - expenses
    ex_rate = rates['SDG'] / rates[c_info['curr']]

with col2:
    st.subheader("📊 Analytics")
    df = pd.DataFrame({"Item": ["Net", "Tax", "Ins"], "Value": [net_v, tax_v, ins_v]})
    st.plotly_chart(px.pie(df, values='Value', names='Item', hole=0.5))

# 5. النتائج النهائية
st.divider()
st.metric(T["net"], f"{net_v:,.2f} {c_info['curr']}")
st.metric(T["rem"], f"{rem_v:,.2f} {c_info['curr']}")
if selected_country != "Sudan 🇸🇩":
    st.metric(T["sdg"], f"{(net_v * ex_rate):,.0f} SDG")

# 6. تصدير التقرير
st.subheader(T["export"])
csv = pd.DataFrame({"Field": ["Country", "Net"], "Value": [selected_country, net_v]}).to_csv().encode('utf-8-sig')
st.download_button("⬇️ Download CSV", csv, "Report.csv", "text/csv")
st.divider()
st.subheader("💾 Database Management / إدارة البيانات")

if st.button("Save this Calculation / حفظ هذه العملية"):
    save_record(selected_country, net_val, rem_v)
    st.success("Successfully saved to database! / تم الحفظ بنجاح")

if st.checkbox("Show My History / عرض السجلات المحفوظة"):
    history_df = get_all_records()
    st.dataframe(history_df, use_container_width=True) 
st.divider()
st.subheader("💾 Database Management / إدارة البيانات")

if st.button("Save this Calculation / حفظ هذه العملية"):
    save_record(selected_country, net_val, rem_v)
    st.success("Successfully saved to database! / تم الحفظ بنجاح")

if st.checkbox("Show My History / عرض السجلات المحفوظة"):
    history_df = get_all_records()
    st.dataframe(history_df, use_container_width=True)
