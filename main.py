import streamlit as st
import plotly.express as px
import pandas as pd

# 1. إعدادات الصفحة الاحترافية
st.set_page_config(
    page_title="المحاسب الذكي - نسخة السودان والخليج",
    page_icon="💰",
    layout="wide"
)

# تحسين المظهر العام
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stButton>button { width: 100%; border-radius: 10px; height: 3em; background-color: #2ecc71; color: white; }
    </style>
    """, unsafe_content_ Harris=True)

# 2. العنوان الرئيسي مع الأعلام
st.title("🇸🇩 🇸🇦 🇪🇬 منظومة المحاسب الذكي")
st.subheader("تحليل الرواتب والضرائب للمغتربين والجاليات العربية")
st.markdown("---")

# 3. القائمة الجانبية للإعدادات
st.sidebar.header("⚙️ إعدادات الحساب")
country = st.sidebar.selectbox(
    "اختر الدولة المستهدفة:",
    ["السودان 🇸🇩", "السعودية 🇸🇦", "مصر 🇪🇬", "الإمارات 🇦🇪"]
)

# تحديد العملة والضريبة بناءً على الدولة المختار
if "السودان" in country:
    currency = "جنيه سوداني (SDG)"
    tax_rate = 0.10  # نسبة افتراضية لضريبة الدخل
    flag = "🇸🇩"
elif "السعودية" in country:
    currency = "ريال سعودي (SAR)"
    tax_rate = 0.00  # لا توجد ضريبة دخل حالياً للأفراد
    flag = "🇸🇦"
elif "مصر" in country:
    currency = "جنيه مصري (EGP)"
    tax_rate = 0.22
    flag = "🇪🇬"
else:
    currency = "درهم إماراتي (AED)"
    tax_rate = 0.00
    flag = "🇦🇪"

# 4. مدخلات البيانات
col1, col2 = st.columns(2)
with col1:
    name = st.text_input("اسم الموظف / المستخدم:", "المستخدم الذكي")
    basic_salary = st.number_input(f"الراتب الأساسي ({currency}):", min_value=0.0, value=100000.0 if "السودان" in country else 5000.0)

with col2:
    allowances = st.number_input(f"البدلات والحوافز ({currency}):", min_value=0.0, value=0.0)
    extra_tax = st.sidebar.slider("تعديل نسبة الاستقطاع يدويًا (%)", 0, 100, int(tax_rate*100)) / 100

# 5. الحسابات البرمجية
total_before_tax = basic_salary + allowances
deductions = total_before_tax * extra_tax
net_salary = total_before_tax - deductions

# 6. عرض النتائج
st.markdown(f"### 📊 نتائج التحليل لـ {country}")
c1, c2, c3 = st.columns(3)

with c1:
    st.metric("إجمالي المستحق", f"{total_before_tax:,.2f}")
with c2:
    st.metric("الاستقطاعات / الضرائب", f"- {deductions:,.2f}", delta_color="inverse")
with c3:
    st.metric("الصافي النهائي ✅", f"{net_salary:,.2f} {flag}")

# 7. الرسم البياني التفاعلي
st.markdown("---")
col_chart, col_info = st.columns([2, 1])

with col_chart:
    df_plot = pd.DataFrame({
        "الصنف": ["الصافي", "الاستقطاعات"],
        "المبلغ": [net_salary, deductions]
    })
    fig = px.pie(df_plot, values='المبلغ', names='الصنف', hole=0.5,
                 title=f"توزيع الدخل في {country}",
                 color_discrete_sequence=['#2ecc71', '#e74c3c'])
    st.plotly_chart(fig, use_container_width=True)

with col_info:
    st.info(f"""
    **معلومات سريعة:**
    * العملة: {currency}
    * الحالة الخصوصية: آمنة تماماً
    * هذا التقرير مخصص لـ {name}
    """)
    if st.button("توليد رابط التقرير"):
        st.success("تم تحديث البيانات! يمكنك الآن نسخ رابط المتصفح ومشاركته.")

st.markdown("---")
st.caption("تم التطوير بواسطة: Replit AI & User | نسخة 2026 المطورة")
