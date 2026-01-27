import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from database import init_db, save_record, get_all_records

# 1. إعدادات الصفحة الأساسية وتفعيل قاعدة البيانات
st.set_page_config(page_title="Global Smart Accountant Pro", page_icon="🌍", layout="wide")
init_db()  # تشغيل محرك قاعدة البيانات

# 2. نظام حماية الدخول (Security Gate)
st.sidebar.subheader("🔒 Secure Access / الدخول الآمن")
password = st.sidebar.text_input("Enter Password / أدخل كلمة المرور", type="password")

MY_PASSWORD = "admin" # يمكنك تغييرها لاحقاً

if password == MY_PASSWORD:
    st.sidebar.success("Access Granted / تم السماح بالدخول")
    
    # --- بداية محتوى التطبيق المحمي ---
    
    # جلب أسعار الصرف الحية
    @st.cache_data(ttl=3600)
    def get_live_rates():
        try:
            url = "https://api.exchangerate-api.com/v4/latest/USD"
            return requests.get(url).json()['rates']
        except:
            return {"SDG": 600.0, "SAR": 3.75, "AED": 3.67, "QAR": 3.64, "OMR": 0.38, "EGP": 48.0, "GBP": 0.79, "KES": 130.0}

    rates = get_live_rates()

    # نظام اللغات
    lang = st.sidebar.radio("Language / اللغة", ["العربية", "English"])
    
    texts = {
        "العربية": {
            "title": "🌍 المحاسب الدولي الذكي Pro",
            "entry": "📝 البيانات المالية",
            "net": "صافي الراتب",
            "rem": "الادخار المتوقع",
            "sdg": "بالجنيه السوداني:",
            "ai": "💡 المستشار الذكي:",
            "history": "📜 السجل التاريخي",
            "trend": "📈 تحليل التطور"
        },
        "English": {
            "title": "🌍 Global Smart Accountant Pro",
            "entry": "📝 Financial Data",
            "net": "Net Salary",
            "rem": "Expected Savings",
            "sdg": "In SDG:",
            "ai": "💡 AI Advisor:",
            "history": "📜 History",
            "trend": "📈 Savings Trend"
        }
    }
    T = texts[lang]

    # قاعدة بيانات الدول الموسعة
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
    
    # تقسيم الشاشة
    col1, col2 = st.columns(2)
    with col1:
        st.subheader(T["entry"])
        selected_country = st.selectbox("Select Country / اختر الدولة", list(country_data.keys()))
        c_info = country_data[selected_country]
        
        basic = st.number_input("Basic Salary / الراتب الأساسي", value=5000)
        allow = st.number_input("Allowances / البدلات", value=1000)
        expenses = st.number_input("Monthly Expenses / المصاريف", value=2500)
        
        # العمليات الحسابية
        total = basic + allow
        tax_val = total * c_info["tax"]
        ins_val = total * c_info["ins"]
        net_val = total - (tax_val + ins_val)
        remaining = net_val - expenses
        
        # حساب سعر الصرف للسوداني
        exchange_to_sdg = rates['SDG'] / rates[c_info['curr']]

    with col2:
        st.subheader("📊 Analytics / التحليل")
        pie_df = pd.DataFrame({
            "Category": ["Net Salary", "Tax", "Insurance"],
            "Amount": [net_val, tax_val, ins_val]
        })
        fig = px.pie(pie_df, values='Amount', names='Category', hole=0.4)
        st.plotly_chart(fig, use_container_width=True)

    # عرض النتائج
    st.divider()
    r1, r2, r3 = st.columns(3)
    r1.metric(T["net"], f"{net_val:,.2f} {c_info['curr']}")
    r2.metric(T["rem"], f"{remaining:,.2f} {c_info['curr']}")
    if selected_country != "Sudan 🇸🇩":
        r3.metric(T["sdg"], f"{(net_val * exchange_to_sdg):,.0f} SDG")

    # --- حفظ البيانات والرسوم البيانية ---
    st.divider()
    if st.button("💾 Save Calculation / حفظ العملية"):
        save_record(selected_country, net_val, remaining)
        st.success("Saved to database successfully!")

    # عرض التوجه المالي (الرسم البياني)
    if st.checkbox(T["trend"]):
        history_df = get_all_records()
        if not history_df.empty:
            history_df['date'] = pd.to_datetime(history_df['date'])
            fig_line = px.line(history_df.sort_values('date'), x='date', y='remaining', markers=True, title="Savings Over Time")
            st.plotly_chart(fig_line, use_container_width=True)

    # عرض جدول البيانات
    if st.checkbox(T["history"]):
        st.dataframe(get_all_records(), use_container_width=True)

else:
    if password != "":
        st.error("Wrong Password! / كلمة مرور خاطئة")
    st.warning("Please enter password in sidebar / يرجى إدخال كلمة المرور في القائمة الجانبية")
    st.stop() # منع تنفيذ الكود إذا لم يتم إدخال الباسورد
