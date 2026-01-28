import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import sqlite3
from datetime import datetime

# 1. إعدادات المنصة الأساسية
st.set_page_config(page_title="المحاسب الآمن", layout="wide")

# 2. تهيئة قاعدة البيانات داخلياً
def init_db():
    conn = sqlite3.connect('finance_data.db')
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS records (date TEXT, country TEXT, net_salary REAL, remaining REAL)')
    conn.commit()
    conn.close()

init_db()

# 3. نظام بوابة الدخول (كلمة السر)
if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False

if not st.session_state['authenticated']:
    st.title("🔐 بوابة الدخول الآمن")
    pwd = st.text_input("أدخل كلمة المرور (admin)", type="password")
    if st.button("دخول"):
        if pwd == "admin":
            st.session_state['authenticated'] = True
            st.rerun()
        else:
            st.error("كلمة المرور غير صحيحة")
    st.stop()

# --- الكود أدناه يظهر فقط بعد كتابة admin ---

# 4. جلب أسعار الصرف الحية
@st.cache_data(ttl=3600)
def get_rates():
    try:
        url = "https://api.exchangerate-api.com/v4/latest/USD"
        return requests.get(url).json()['rates']
    except:
        return {"SDG": 600.0, "SAR": 3.75, "EGP": 48.0}

rates = get_rates()

st.title("🌍 المحاسب الدولي الذكي - النسخة المؤمنة")

# 5. واجهة الحسابات
countries = {
    "Saudi Arabia 🇸🇦": {"tax": 0.0, "ins": 0.09, "curr": "SAR"},
    "UAE 🇦🇪": {"tax": 0.0, "ins": 0.02, "curr": "AED"},
    "Egypt 🇪🇬": {"tax": 0.15, "ins": 0.11, "curr": "EGP"},
    "Sudan 🇸🇩": {"tax": 0.05, "ins": 0.08, "curr": "SDG"}
}

col1, col2 = st.columns(2)
with col1:
    country = st.selectbox("اختر الدولة", list(countries.keys()))
    info = countries[country]
    salary = st.number_input("الراتب الكلي", value=5000)
    expenses = st.number_input("المصاريف", value=2000)
    
    net = salary - (salary * (info["tax"] + info["ins"]))
    rem = net - expenses
    sdg_rate = rates['SDG'] / rates[info['curr']]

with col2:
    st.subheader("📊 تحليل الميزانية")
    st.plotly_chart(px.pie(values=[net, salary-net], names=["صافي الراتب", "خصومات"], hole=0.5))

st.divider()
c1, c2, c3 = st.columns(3)
c1.metric("الصافي", f"{net:,.2f} {info['curr']}")
c2.metric("الادخار المتوقع", f"{rem:,.2f} {info['curr']}")
c3.metric("بالسوداني", f"{(net * sdg_rate):,.0f} SDG")

# 6. حفظ وعرض السجلات
if st.button("💾 حفظ البيانات"):
    conn = sqlite3.connect('finance_data.db')
    conn.cursor().execute("INSERT INTO records VALUES (?, ?, ?, ?)", 
                       (datetime.now().strftime("%Y-%m-%d"), country, net, rem))
    conn.commit()
    conn.close()
    st.success("تم الحفظ بنجاح!")

if st.checkbox("📜 إظهار السجل التاريخي"):
    conn = sqlite3.connect('finance_data.db')
    df = pd.read_sql_query("SELECT * FROM records ORDER BY date DESC", conn)
    conn.close()
    st.table(df)
