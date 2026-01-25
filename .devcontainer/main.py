import streamlit as st
import pandas as pd
import plotly.express as px

# إعدادات الواجهة الاحترافية
st.set_page_config(page_title="المحاسب الذكي", page_icon="🇸🇩", layout="wide")

st.title("🇸🇩 منظومة المحاسب الذكي للمغتربين")
st.markdown("---")

# القائمة الجانبية
with st.sidebar:
    st.header("⚙️ المدخلات الأساسية")
    salary = st.number_input("الراتب الأساسي:", min_value=0, value=5000)
    country = st.selectbox("الدولة:", ["السودان 🇸🇩", "السعودية 🇸🇦", "الإمارات 🇦🇪", "قطر 🇶🇦"])
    st.write("تم تصميم هذا التطبيق لخدمة السودانيين في الداخل والخارج.")

# حسابات افتراضية
tax = salary * 0.05
net = salary - tax

# عرض النتائج
c1, c2 = st.columns(2)
c1.metric("إجمالي الراتب", f"{salary:,}")
c2.metric("الصافي التقديري", f"{net:,}")

if st.button("إطلاق بالونات النجاح! 🎈"):
    st.balloons()
    st.success(f"تم الحساب بنجاح لدولة {country}")
