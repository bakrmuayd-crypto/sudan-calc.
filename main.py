import streamlit as st
import pandas as pd
import plotly.express as px

# إعداد الصفحة الاحترافي
st.set_page_config(page_title="AI Financial Consultant", page_icon="🏦", layout="wide")

# --- 1. نظام إدارة اللغات ---
with st.sidebar:
    st.header("⚙️ Settings / الإعدادات")
    lang = st.radio("Choose Language / اختر اللغة:", ["العربية", "English"])
    st.divider()
    st.info("AI Advisor is Online / المستشار الذكي متصل" if lang == "English" else "المستشار الذكي متصل الآن")

# القاموس الدولي للنصوص
texts = {
    "العربية": {
        "title": "🏦 منظومة المحاسب المالي الدولي الذكي",
        "sidebar_rate": "سعر صرف العملة مقابل الجنيه السوداني:",
        "country": "اختر دولة الإقامة:",
        "salary": "الراتب الأساسي:",
        "allowance": "إجمالي البدلات:",
        "expenses": "تقدير المصاريف الشهرية (سكن، أكل..):",
        "net": "صافي الراتب",
        "tax": "الضرائب المستقطعة",
        "ins": "التأمينات الاجتماعية",
        "rem": "المبلغ المتبقي للادخار",
        "ai_advice": "💡 تحليل المستشار المالي الذكي:",
        "sdg_val": "القيمة بالجنيه السوداني:"
    },
    "English": {
        "title": "🏦 AI Global Financial Consultant",
        "sidebar_rate": "Exchange rate to SDG:",
        "country": "Select Country of Residence:",
        "salary": "Basic Salary:",
        "allowance": "Total Allowances:",
        "expenses": "Estimated Monthly Expenses:",
        "net": "Net Salary",
        "tax": "Taxes Deducted",
        "ins": "Social Insurance",
        "rem": "Remaining for Savings",
        "ai_advice": "💡 AI Financial Analysis:",
        "sdg_val": "Value in SDG:"
    }
}
T = texts[lang]

with st.sidebar:
    sdg_rate = st.number_input(T["sidebar_rate"], value=450.0)

st.title(T["title"])

# --- 2. قاعدة البيانات الضريبية الدولية ---
country_data = {
    "Saudi Arabia 🇸🇦": {"tax": 0.0, "ins": 0.09, "curr": "SAR"},
    "UAE 🇦🇪": {"tax": 0.0, "ins": 0.02, "curr": "AED"},
    "Kenya 🇰🇪": {"tax": 0.30, "ins": 0.06, "curr": "KES"},
    "Uganda 🇺🇬": {"tax": 0.30, "ins": 0.05, "curr": "UGX"},
    "Sudan 🇸🇩": {"tax": 0.05, "ins": 0.08, "curr": "SDG"}
}

# --- 3. واجهة إدخال البيانات ---
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📝 Data Entry / إدخال البيانات")
    selected_country = st.selectbox(T["country"], list(country_data.keys()))
    basic = st.number_input(T["salary"], min_value=0, value=5000)
    allow = st.number_input(T["allowance"], min_value=0, value=1000)
    expenses = st.number_input(T["expenses"], min_value=0, value=2000)
    
    total_income = basic + allow
    c_info = country_data[selected_country]
    
    # الحسابات المالية
    tax_val = total_income * c_info["tax"]
    ins_val = total_income * c_info["ins"]
    net_val = total_income - (tax_val + ins_val)
    remaining = net_val - expenses

with col2:
    st.subheader("📊 Analytics / التحليل البياني")
    plot_df = pd.DataFrame({
        "Category": [T["net"], T["tax"], T["ins"]],
        "Amount": [net_val, tax_val, ins_val]
    })
    fig = px.pie(plot_df, values='Amount', names='Category', hole=0.5, 
                 color_discrete_sequence=px.colors.sequential.RdBu)
    st.plotly_chart(fig, use_container_width=True)

# --- 4. عرض النتائج والمستشار الذكي ---
st.divider()
res1, res2, res3 = st.columns(3)
res1.metric(T["net"], f"{net_val:,.2f} {c_info['curr']}")
res2.metric(T["rem"], f"{remaining:,.2f} {c_info['curr']}")
if selected_country != "Sudan 🇸🇩":
    res3.metric(T["sdg_val"], f"{(net_val * sdg_rate):,.0f} SDG")

# منطقة المستشار الذكي
st.info(T["ai_advice"])
if net_val > 0:
    savings_ratio = (remaining / net_val) * 100
    if lang == "العربية":
        if remaining < 0:
            advice = "⚠️ تحذير مالي: مصاريفك تتجاوز دخلك الصافي. يجب إعادة النظر في السكن أو تقليل المصاريف الجانبية فوراً."
        elif savings_ratio < 20:
            advice = f"💡 نصيحة: ادخارك الحالي ({savings_ratio:.1f}%) ضعيف. حاول رفع نسبة الادخار لتأمين مستقبلك في {selected_country}."
        else:
            advice = f"✅ رائع: أنت تدخر {savings_ratio:.1f}% من صافي دخلك. هذا وضع مالي ممتاز ومستقر."
    else:
        if remaining < 0:
            advice = "⚠️ Financial Alert: Your expenses exceed your net income. Redesign your budget immediately!"
        elif savings_ratio < 20:
            advice = f"💡 Advice: Your savings rate ({savings_ratio:.1f}%) is low. Try to increase it for better financial security in {selected_country}."
        else:
            advice = f"✅ Excellent: You are saving {savings_ratio:.1f}% of your net income. You are on the right track!"
    st.success(advice)
