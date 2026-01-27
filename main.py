import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import sqlite3
from datetime import datetime

# 1. إعدادات المنصة وتشغيل قاعدة البيانات المدمجة
st.set_page_config(page_title="Global Smart Accountant Pro", page_icon="🌍", layout="wide")

def init_db():
    conn = sqlite3.connect('finance_data.db')
    c = conn.cursor()
    # جدول المستخدمين والسجلات
    c.execute('CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS records (username TEXT, date TEXT, country TEXT, net_salary REAL, remaining REAL)')
    conn.commit()
    conn.close()

init_db()

# 2. نظام إدارة الجلسات والمستخدمين
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
    st.session_state['username'] = ""

def login_user(user, pwd):
    conn = sqlite3.connect('finance_data.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (user, pwd))
    result = c.fetchone()
    conn.close()
    return result

def register_user(user, pwd):
    try:
        conn = sqlite3.connect('finance_data.db')
        c = conn.cursor()
        c.execute("INSERT INTO users VALUES (?, ?)", (user, pwd))
        conn.commit()
        conn.close()
        return True
    except:
        return False

# 3. واجهة الدخول والتسجيل في القائمة الجانبية
with st.sidebar:
    st.title("🔐 Secure Access")
    if not st.session_state['logged_in']:
        mode = st.radio("Mode", ["Login", "Sign Up"])
        user_input = st.text_input("Username")
        pass_input = st.text_input("Password", type="password")
        
        if mode == "Login":
            if st.button("Log In"):
                if login_user(user_input, pass_input):
                    st.session_state['logged_in'] = True
                    st.session_state['username'] = user_input
                    st.rerun()
                else:
                    st.error("Invalid Username or Password")
        else:
            if st.button("Register"):
                if register_user(user_input, pass_input):
                    st.success("Account created! You can login now.")
                else:
                    st.error("Username already taken.")
    else:
        st.success(f"Welcome, {st.session_state['username']}!")
        if st.button("Log Out"):
            st.session_state['logged_in'] = False
            st.session_state['username'] = ""
            st.rerun()

# 4. محتوى التطبيق المحمي (يعمل فقط بعد تسجيل الدخول)
if st.session_state['logged_in']:
    current_user = st.session_state['username']
    
    # جلب أسعار الصرف الحية
    @st.cache_data(ttl=3600)
    def get_rates():
        try:
            return requests.get("https://api.exchangerate-api.com/v4/latest/USD").json()['rates']
        except:
            return {"SDG": 600.0, "SAR": 3.75, "AED": 3.67, "QAR": 3.64, "EGP": 48.0, "GBP": 0.79}

    rates = get_rates()
    st.title(f"🌍 {current_user}'s Financial Dashboard")

    # قاعدة بيانات الدول
    country_data = {
        "Saudi Arabia 🇸🇦": {"tax": 0.0, "ins": 0.09, "curr": "SAR"},
        "UAE 🇦🇪": {"tax": 0.0, "ins": 0.02, "curr": "AED"},
        "Qatar 🇶🇦": {"tax": 0.0, "ins": 0.05, "curr": "QAR"},
        "Egypt 🇪🇬": {"tax": 0.15, "ins": 0.11, "curr": "EGP"},
        "Sudan 🇸🇩": {"tax": 0.05, "ins": 0.08, "curr": "SDG"}
    }

    col1, col2 = st.columns(2)
    with col1:
        country = st.selectbox("Select Country", list(country_data.keys()))
        c_info = country_data[country]
        salary = st.number_input("Total Salary", value=5000)
        expenses = st.number_input("Expenses", value=2000)
        
        net_val = salary - (salary * (c_info["tax"] + c_info["ins"]))
        rem_val = net_val - expenses
        sdg_val = net_val * (rates['SDG'] / rates[c_info['curr']])

    with col2:
        st.subheader("📊 My Distribution")
        st.plotly_chart(px.pie(values=[net_val, salary-net_val], names=["Net", "Deductions"], hole=0.5))

    # عرض المقياس السريع
    st.divider()
    m1, m2, m3 = st.columns(3)
    m1.metric("Net Income", f"{net_val:,.2f} {c_info['curr']}")
    m2.metric("Savings", f"{rem_val:,.2f} {c_info['curr']}")
    m3.metric("SDG Value", f"{sdg_val:,.0f} SDG")

    # 5. إدارة السجلات الشخصية (قاعدة البيانات)
    st.divider()
    if st.button("💾 Save to My Records"):
        conn = sqlite3.connect('finance_data.db')
        c = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        c.execute("INSERT INTO records VALUES (?, ?, ?, ?, ?)", (current_user, now, country, net_val, rem_val))
        conn.commit()
        conn.close()
        st.success("Record Saved!")

    if st.checkbox("📜 View My History"):
        conn = sqlite3.connect('finance_data.db')
        df = pd.read_sql_query("SELECT date, country, net_salary, remaining FROM records WHERE username=? ORDER BY date DESC", conn, params=(current_user,))
        conn.close()
        st.dataframe(df, use_container_width=True)

else:
    st.info("👋 Welcome! Please Log In or Sign Up in the sidebar to manage your finances securely.")
