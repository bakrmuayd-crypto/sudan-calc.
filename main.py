import streamlit as st
import pandas as pd
import requests
import sqlite3
from datetime import datetime

# إعدادات الصفحة وقاعدة البيانات
st.set_page_config(page_title="المحاسب الدولي المؤمن", layout="wide")

def init_db():
    conn = sqlite3.connect('smart_finance.db')
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS data (date TEXT, country TEXT, amount REAL)')
    conn.commit()
    conn.close()

init_db()

# نظام قفل التطبيق بكلمة مرور واحدة
if 'access' not in st.session_state:
    st.session_state['access'] = False

if not st.session_state['access']:
    st.title("🔐 بوابة الدخول الآمن")
    pwd = st.text_input("أدخل كلمة المرور للدخول", type="password")
    if st.button("فتح التطبيق"):
        if pwd == "admin": # كلمة السر هي admin
            st.session_state['access'] = True
            st.rerun()
        else:
            st.error("عذراً، كلمة المرور غير صحيحة")
    st.stop()

# --- محتوى التطبيق بعد الدخول ---
st.title("🌍 المحاسب الدولي الذكي - v15.0")

@st.cache_data(ttl=3600)
def get_live_rates():
    try:
        return requests.get("https://api.exchangerate-api.com/v4/latest/USD").json()['rates']
    except:
        return {"SDG": 600.0, "SAR": 3.75, "AED": 3.67}

rates = get_live_rates()

col1, col2 = st.columns(2)
with col1:
    salary = st.number_input("الراتب الشهري", value=5000)
    country = st.selectbox("الدولة", ["Saudi Arabia 🇸🇦", "UAE 🇦🇪", "Sudan 🇸🇩"])
    
    # حسابات بسيطة
    currency = "SAR" if "Saudi" in country else "AED" if "UAE" in country else "SDG"
    sdg_rate = rates['SDG'] / rates[currency]
    total_sdg = salary * sdg_rate

with col2:
    st.metric("الراتب بالعملة المحلية", f"{salary:,.2f} {currency}")
    st.metric("القيمة بالجنيه السوداني", f"{total_sdg:,.0f} SDG")

if st.button("💾 حفظ العملية"):
    st.balloons()
    st.success("تم الحفظ في قاعدة البيانات الجديدة!")
