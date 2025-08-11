# A/B Testing Project

## Overview
This project implements **A/B testing** to compare two variants of a product (Variant A and Variant B) and determine if there is a **statistically significant** difference in their performance.

We use **hypothesis testing** to validate whether observed differences are due to real changes or random chance.

---

## Objective
The main goal is to:
1. Compare performance metrics (e.g., conversion rates) of two variants.
2. Test if the difference is **statistically significant**.
3. Make a **data-driven decision** to accept or reject the null hypothesis.

---

## Project Steps
1. **Data Collection**
   - Gather user interaction data for both variants.
   - Record number of users and conversions for each.

2. **Define Hypotheses**
   - **Null Hypothesis (H₀)**: There is **no difference** between Variant A and Variant B.
   - **Alternative Hypothesis (H₁)**: There **is a difference** between Variant A and Variant B.

3. **Choose a Metric**
   - Example: **Conversion Rate** = `Conversions / Total Users`.

4. **Statistical Test**
   - Use a **two-proportion z-test** to compare conversion rates.
   - Calculate **p-value**.

5. **Decision Rule**
   - If **p-value < α** (e.g., α = 0.05), reject H₀ → difference is significant.
   - Else, fail to reject H₀ → difference is not significant.

6. **Conclusion**
   - Document insights and decide whether to adopt Variant B.

---

## What is a p-value?
The **p-value** is the probability of getting the observed (or more extreme) result **if the null hypothesis is true**.

- **Small p-value (≤ α)** → Strong evidence against H₀ → Reject H₀.
- **Large p-value (> α)** → Weak evidence against H₀ → Fail to reject H₀.

---

## Example Calculation

Given:
- **Variant A**: 1000 users, 200 conversions
- **Variant B**: 950 users, 220 conversions

Steps:
1. Compute conversion rates:
   - `CR_A = 200 / 1000 = 0.20`
   - `CR_B = 220 / 950 ≈ 0.2316`

2. Run **two-proportion z-test**.
3. Get **p-value** (e.g., 0.045).
4. Since **0.045 < 0.05**, reject H₀ → B performs significantly better.

## Requirements
```bash
pip install streamlit pandas numpy statsmodels matplotlib seaborn
```
##How to run streamlit

```bash
streamlit run app.py
```
---
