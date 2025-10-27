import streamlit as st
import jdatetime
from datetime import datetime
from dateutil.relativedelta import relativedelta
import pandas as pd

# ---- Page Setup ----
st.set_page_config(page_title="محاسبه‌گر وام ", layout="centered")

# ---- Persian Font + RTL ----
st.markdown("""
    <style>
    @import url('https://cdn.jsdelivr.net/gh/rastikerdar/vazir-font@v30.1.0/dist/font-face.css');
    html, body, [class*="css"]  {
        direction: rtl;
        font-family: 'Vazir', sans-serif;
    }
    h1, h2, h3, h4, h5, h6, p, label {
        text-align: right;
    }
    .stButton>button {
        width: 100%;
        background-color: #008CBA;
        color: white;
        font-weight: bold;
        font-size: 22px;
        padding: 15px 0;
        border-radius: 12px;
        border: none;
    }
    .stButton>button:hover {
        background-color: #0077A8;
    }
    .stDataFrame {
        direction: rtl !important;
        text-align: center !important;
    }
    </style>
""", unsafe_allow_html=True)

# ---- App Title ----
st.title("محاسبه گر وام")

# ---- Inputs ----
st.header("ورودی‌ها")
loan_amount = st.number_input("وام (تومان)", min_value=0.0, value=100.0, step=1.0, format="%.2f")
profit_percent = st.number_input("درصد سود سالانه (%)", min_value=0.0, value=24.0, step=0.1, format="%.2f")
install_gap = st.selectbox("فاصله اقساط (ماه)", [1, 2, 4])
num_installments = st.number_input("تعداد اقساط", min_value=1, value=4, step=1)
start_persian = st.text_input("(تاریخ شروع - مثلا 1404/01/05)", "1404/01/05")

# ---- Calculate Button ----
if st.button(" محاسبه کن"):
    try:
        y, m, d = map(int, start_persian.split("/"))
        start_date_shamsi = jdatetime.date(y, m, d)
    except Exception:
        st.error("❌ لطفاً تاریخ شمسی را به‌صورت صحیح وارد کنید (مثلاً 1404/01/05)")
        st.stop()

    fixed_day = start_date_shamsi.day

    # ---- Calculations ----
    profit_rate = profit_percent / 100
    profit_per_gap = loan_amount * profit_rate * install_gap / 12 
    last_payment = loan_amount + profit_per_gap

    installments = []

    for i in range(num_installments):
        # Add months in Gregorian calendar, then convert back
        next_date_greg = start_date_shamsi.togregorian() + relativedelta(months=i * install_gap)
        next_date_shamsi = jdatetime.date.fromgregorian(date=next_date_greg)

        y, m = next_date_shamsi.year, next_date_shamsi.month
        try:
            fixed_date = jdatetime.date(y, m, fixed_day)
        except ValueError:
            # fallback to last day if shorter month
            fixed_date = jdatetime.date(y, m, jdatetime.j_days_in_month[m - 1])

        date_str = f"{fixed_date.year}/{fixed_date.month:02d}/{fixed_date.day:02d}"
        amount = profit_per_gap if i < num_installments - 1 else last_payment

        installments.append({
            "شماره قسط": i + 1,
            "تاریخ قسط": date_str,
            "مبلغ قسط (تومان)": round(amount, 2)
        })

    df = pd.DataFrame(installments)

    # ---- Results ----
    st.markdown("---")
    st.header("نتایج محاسبه")

    st.write(f" مبلغ هر قسط (به‌جز آخر): **{profit_per_gap:,.2f}** تومان")
    st.write(f"مبلغ قسط آخر: **{last_payment:,.2f}** تومان")
    total_sum = df['مبلغ قسط (تومان)'].sum()
    st.write(f" مجموع کل بازپرداخت: **{total_sum:,.2f}** تومان")

    # ---- st.markdown(
    df_reset = df.reset_index(drop=False)
    st.dataframe(df_reset[['شماره قسط', 'تاریخ قسط', 'مبلغ قسط (تومان)']])


