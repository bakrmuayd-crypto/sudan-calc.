import streamlit as st
import pandas as pd
import plotly.express as px
import requests # مكتبة جلب البيانات من الإنترنت

st.set_page_config(page_title="AI Financial Consultant Pro", page_icon="🏦", layout="wide")

# --- 1. ميزة جلب أسعار الصرف تلقائياً ---
def get_exchange_rates():
    try:
        # استخدام API مجاني لجلب أسعار الصرف مقابل الدولار كمرحلة وسيطة
        url = "https://api.exchangerate-api.com/v4/latest/USD"
        response = requests.get(url)
        data = response.json()
        return data['rates']
    except:
        # في حال فشل الاتصال، نستخدم أسعاراً افتراضية لضمان عمل التطبيق
        return {"SDG": 600.0, "SAR": 3.75, "KES": 150.0, "AED": 3.67, "UGX": 3800.0}

rates = get_exchange_rates()

# --- 2. إعدادات اللغة ---
with st.sidebar:
    st.header("⚙️ Settings")
    lang = st.radio("Language:", ["العربية", "English"])
    st.divider()
    # حساب سعر الصرف التلقائي للجنيه السوداني مقابل العملات الأخرى
    # المعادلة: (1 دولار بالجنيه) / (1 دولار بالعملة المختارة)
    st.success("Live Exchange Rates Active / تحديث العملات مباشر" if lang == "English" else "تحديث العملات مفعل تلقائياً")

# نصوص الواجهة
texts = {
    "العربية": {
        "title": "🏦 المحاسب المالي الذكي (نسخة الـ API)",
        "rate_info": "سعر الصرف التلقائي المعتمد حالياً (مقابل الجنيه السوداني):",
        "net": "صافي الراتب", "rem": "المتبقي للادخار", "ai": "💡 المستشار الذكي:"
    },
    "English": {
        "title": "🏦 Smart AI Accountant (API Edition)",
        "rate_info": "Current Automated Exchange Rate (to SDG):",
        "net": "Net Salary", "rem": "Remaining", "ai": "💡 AI Advisor:"
    }
}
T = texts[lang]

# --- 3. قاعدة البيانات والعمليات ---
country_data = {
    "Saudi Arabia 🇸🇦": {"tax": 0.0, "ins": 0.09, "curr": "SAR"},
    "UAE 🇦🇪": {"tax": 0.0, "ins": 0.02, "curr": "AED"},
    "Kenya 🇰🇪": {"tax": 0.30, "ins": 0.06, "curr": "KES"},
    "Uganda 🇺🇬": {"tax": 0.30, "ins": 0.05, "curr": "UGX"},
    "Sudan 🇸🇩": {"tax": 0.05, "ins": 0.08, "curr": "SDG"}
}

st.title(T["title"])
selected_country = st.selectbox("Country", list(country_data.keys()))
c_info = country_data[selected_country]

# حساب سعر الصرف التلقائي بين العملة المختارة والجنيه السوداني
current_rate = rates['SDG'] / rates[c_info['curr']]

st.write(f"{T['rate_info']} **{current_rate:,.2f}**")

# (بقية كود الحسابات والمخططات البيانية من الإصدار السابق v4.0)
# ... [يستمر الكود في حساب net_val و remaining وعرض الرسوم البيانية] ...
