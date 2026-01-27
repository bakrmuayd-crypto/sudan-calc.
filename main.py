import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import sqlite3
from datetime import datetime

# 1. إعدادات المنصة (فتح التطبيق فوراً)
st.set_page_config(page_title="Global Smart Accountant", layout="wide")

# 2. محرك قاعدة البيانات مع إصلاح الأخطاء التلقائي
def init_db():
    conn = sqlite3.connect('finance_data.db')
    c = conn.cursor()
    # إنشاء الجداول إذا لم تكن موجودة لمنع الخطأ الأحمر
    c.execute('CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS records (username TEXT, date TEXT, country TEXT, net_salary REAL, remaining REAL)')
    conn.commit()
    conn.close()

init_db()

# 3. جلب أسعار الصرف (API الحية)
@st.cache_data(ttl=3600)
def get_rates():
    try:
        url = "https://api.exchangerate-api.com/v4/latest/USD"
        return requests.get(url).json()['rates']
    except:
        return {"SDG": 600.0, "SAR": 3.75, "AED": 3.67, "QAR": 3.64, "EGP": 48.0, "GBP": 0.79}

rates = get_rates()

# 4. واجهة الحسابات المفتوحة (تظهر للجميع بدون كلمة سر)
st.title("🌍 المحاسب الدولي الذكي - النسخة المفتوحة")

countries = {
    "Saudi Arabia 🇸🇦": {"tax": 0.0, "ins": 0.09, "curr": "SAR"},
    "UAE 🇦🇪": {"tax": 0.0, "ins": 0.02, "curr": "AED"},
    "Qatar 🇶🇦": {"tax": 0.0, "ins": 0.05, "curr": "QAR"},
    "Egypt 🇪🇬": {"tax": 0.15, "ins": 0.11, "curr": "EGP"},
    "Sudan 🇸🇩": {"tax": 0.05, "ins": 0.08, "curr": "SDG"}
}

col1, col2 = st.columns(2)
with col1:
    country = st.selectbox("اختر الدولة", list(countries.keys()))
    info = countries[country]
    salary = st.number_input("الراتب الإجمالي", value=5000)
    expenses = st.number_input("المصاريف الشهرية", value=2000)
    
    net = salary - (salary * (info["tax"] + info["ins"]))
    rem = net - expenses
    sdg = net * (rates['SDG'] / rates[info['curr']])

with col2:
    st.subheader("📊 تحليل التوزيع")
    st.plotly_chart(px.pie(values=[net, salary-net], names=["صافي الراتب", "الضرائب والتأمين"], hole=0.5))

st.divider()
c1, c2, c3 = st.columns(3)
c1.metric("الصافي بالنقد المحلي", f"{net:,.2f} {info['curr']}")
c2.metric("الادخار المتوقع", f"{rem:,.2f} {info['curr']}")
c3.metric("القيمة بالسوداني", f"{sdg:,.0f} SDG")

# 5. نظام الحسابات الشخصية الاختياري (Sidebar)
st.sidebar.title("🔒 مساحتك الخاصة")
st.sidebar.write("أنشئ حساباً لحفظ سجلاتك المالية")

menu = st.sidebar.radio("القائمة", ["دخول", "إنشاء حساب جديد", "إخفاء"])

if menu == "إنشاء حساب جديد":
    u = st.sidebar.text_input("اسم المستخدم الجديد")
    p = st.sidebar.text_input("كلمة السر الجديدة", type="password")
    if st.sidebar.button("تسجيل الحساب"):
        try:
            conn = sqlite3.connect('finance_data.db')
            conn.cursor().execute("INSERT INTO users VALUES (?, ?)", (u, p))
            conn.commit()
            conn.close()
            st.sidebar.success("تم إنشاء الحساب! انتقل للدخول.")
        except:
            st.sidebar.error("الاسم مستخدم بالفعل.")

elif menu == "دخول":
    u = st.sidebar.text_input("الاسم")
    p = st.sidebar.text_input("كلمة السر", type="password")
    if u and p:
        conn = sqlite3.connect('finance_data.db')
        res = conn.cursor().execute("SELECT * FROM users WHERE username=? AND password=?", (u, p)).fetchone()
        conn.close()
        
        if res:
            st.sidebar.success(f"مرحباً {u}")
            if st.sidebar.button("💾 حفظ العملية الحالية"):
                conn = sqlite3.connect('finance_data.db')
                conn.cursor().execute("INSERT INTO records VALUES (?, ?, ?, ?, ?)", 
                                   (u, datetime.now().strftime("%Y-%m-%d"), country, net, rem))
                conn.commit()
                conn.close()
                st.sidebar.balloons()
            
            if st.sidebar.checkbox("📜 عرض سجلي التاريخي"):
                conn = sqlite3.connect('finance_data.db')
                df = pd.read_sql_query("SELECT date, country, net_salary, remaining FROM records WHERE username=?", conn, params=(u,))
                conn.close()
                st.table(df)
        else:
            st.sidebar.error("بيانات الدخول غير صحيحة")
