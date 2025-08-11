# app.py
import streamlit as st
import pandas as pd
import numpy as np
from statsmodels.stats.proportion import proportions_ztest, proportion_confint, proportion_effectsize
from statsmodels.stats.power import NormalIndPower
import matplotlib.pyplot as plt

st.set_page_config(page_title="A/B Test — E-commerce Checkout", layout="wide")
st.title("📦 A/B Testing — Checkout Conversion Analysis")
st.markdown("""
This app analyzes an A/B test comparing a **4-step checkout (Control A)** vs **2-step checkout (Variant B)**.
Upload a CSV with columns: **user_id, group (A/B), converted (0/1), device, country, timestamp**.
""")

uploaded_file = st.file_uploader("Upload CSV (or leave empty to use the synthetic dataset)", type="csv")

if uploaded_file is None:
    st.info("Using synthetic dataset (you can also upload your own).")
    df = pd.read_csv("synthetic_ab_ecommerce.csv", parse_dates=['timestamp'])
else:
    try:
        df = pd.read_csv(uploaded_file, parse_dates=['timestamp'])
    except Exception as e:
        st.error(f"Could not read file: {e}")
        st.stop()

st.write("### Data preview")
st.dataframe(df.head())

# Basic validation
required_cols = {'group','converted'}
if not required_cols.issubset(df.columns):
    st.error(f"Dataset must contain columns: {required_cols}")
    st.stop()

# Summary
cr_summary = df.groupby('group')['converted'].agg(['sum','count']).rename(columns={'sum':'conversions','count':'visitors'})
cr_summary['conversion_rate'] = cr_summary['conversions'] / cr_summary['visitors']

st.write("### Conversion Summary")
st.table(cr_summary.assign(conversion_rate_percent = cr_summary['conversion_rate']*100).round(4))

# Metrics
groups = sorted(cr_summary.index.tolist())
if len(groups) < 2:
    st.error("Need at least two groups (A and B).")
    st.stop()

A_label, B_label = groups[0], groups[1]
cr_A = cr_summary.loc[A_label,'conversion_rate']
cr_B = cr_summary.loc[B_label,'conversion_rate']
absolute_lift = cr_B - cr_A
relative_lift = absolute_lift / cr_A * 100

# Statistical test
successes = [int(cr_summary.loc[A_label,'conversions']), int(cr_summary.loc[B_label,'conversions'])]
nobs = [int(cr_summary.loc[A_label,'visitors']), int(cr_summary.loc[B_label,'visitors'])]
stat, pval = proportions_ztest(successes, nobs)

ci_A_low, ci_A_upp = proportion_confint(successes[0], nobs[0], alpha=0.05, method='normal')
ci_B_low, ci_B_upp = proportion_confint(successes[1], nobs[1], alpha=0.05, method='normal')

# Display metrics
st.subheader("Key metrics")
col1, col2, col3 = st.columns(3)
col1.metric(f"CR {A_label}", f"{cr_A:.2%}", "")
col2.metric(f"CR {B_label}", f"{cr_B:.2%}", f"{absolute_lift:.2%}")
col3.metric("Relative lift", f"{relative_lift:.2f}%","")

st.write(f"**z-statistic:** {stat:.4f}   •   **p-value:** {pval:.6f}")
st.write(f"95% CI {A_label}: ({ci_A_low:.3%}, {ci_A_upp:.3%})")
st.write(f"95% CI {B_label}: ({ci_B_low:.3%}, {ci_B_upp:.3%})")

# Plot conversion rates
st.subheader("Conversion rate by group")
fig, ax = plt.subplots(figsize=(6,4))
ax.bar([A_label,B_label], [cr_A, cr_B], yerr=[cr_A-ci_A_low, cr_B-ci_B_low], capsize=8)
ax.set_ylabel("Conversion rate")
ax.set_ylim(0, max(cr_A,cr_B)*1.6)
for i, v in enumerate([cr_A, cr_B]):
    ax.text(i, v+0.001, f"{v:.2%}", ha='center')
st.pyplot(fig)

# Time-series (if timestamp available)
if 'timestamp' in df.columns:
    st.subheader("Daily conversion rate trend")
    df['date'] = pd.to_datetime(df['timestamp']).dt.date
    daily = df.groupby(['date','group'])['converted'].mean().unstack()
    st.line_chart(daily.fillna(0))

# Segmented analysis
st.subheader("Segmented analysis")
seg_col = st.selectbox("Segment by", options=['device','country', 'None'])
if seg_col != 'None' and seg_col in df.columns:
    seg = df.groupby([seg_col,'group'])['converted'].agg(['mean','count']).reset_index()
    seg_wide = seg.pivot(index=seg_col, columns='group', values='mean').fillna(0)
    st.dataframe((seg_wide*100).round(3))
    st.bar_chart(seg_wide)

# Sample size planning tool
st.subheader("Sample size planner")
baseline = st.number_input("Baseline conversion rate (control)", value=float(cr_A), format="%.4f")
mde_pp = st.number_input("Minimum detectable effect (absolute, in percentage points)", value=0.02, step=0.005)
power_target = st.slider("Power", 0.5, 0.99, 0.8)
alpha = st.number_input("Alpha (significance level)", value=0.05, step=0.01)

if st.button("Compute required sample per group"):
    analysis = NormalIndPower()
    effect_size = proportion_effectsize(baseline, baseline + mde_pp)
    required_n = analysis.solve_power(effect_size=effect_size, power=power_target, alpha=alpha, alternative='two-sided')
    st.write(f"Required sample size per group: **{int(np.ceil(required_n)):,}**")

# Recommendation & download
st.subheader("Recommendation")
if pval < 0.05 and absolute_lift > 0:
    st.success(f"Recommend rolling out Variant {B_label}. Absolute lift = {absolute_lift*100:.2f} pp, p = {pval:.4f}")
elif pval < 0.05 and absolute_lift <= 0:
    st.warning("Variant performed worse with statistical significance. Do NOT roll out.")
else:
    st.info("No statistically significant difference. Consider collecting more data or testing targeted variations.")

# Download results CSV (summary)
if st.button("Download results summary CSV"):
    summary = cr_summary.copy()
    summary['ci_low'] = [ci_A_low, ci_B_low]
    summary['ci_high'] = [ci_A_upp, ci_B_upp]
    st.download_button("Click to download", summary.to_csv(index=True).encode('utf-8'), file_name="ab_test_summary.csv")
