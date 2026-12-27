# AI Judgment Section
## Ziptto Night Owl – AI-Assisted Business Decision Making

### 1. Purpose

AI can help Ziptto Night Owl analyse business data, identify operational patterns, detect risks and support better decisions using order, customer, delivery and profitability information.

However, AI should be treated as a decision-support tool rather than an independent decision-maker. Its recommendations must be validated using reliable data and reviewed by business stakeholders.

### 2. Decisions AI Can Make or Recommend

| Business Area | AI Capability | Expected Output |
|---|---|---|
| Demand Forecasting | Analyse historical order patterns | Predict night-time demand |
| Customer Retention | Identify repeat-purchase patterns | Recommend targeted offers |
| Delivery Operations | Analyse delivery times and delays | Identify operational bottlenecks |
| Refund Monitoring | Detect unusual refund patterns | Flag potential issues |
| Profitability | Compare city and time-based contribution | Identify low-margin segments |
| Experiment Analysis | Compare control and treatment groups | Estimate experiment impact |

### 3. Decisions Requiring Human Approval

AI should not independently:
- Approve a company-wide free-delivery rollout.
- Change delivery fees or customer pricing.
- Close stores or reduce operational staff.
- Approve major marketing budgets.
- Make decisions that significantly affect customer experience.

These decisions require approval from authorised finance and business stakeholders.

### 4. Application to the Free Delivery Experiment

The analysis showed:

- Night orders per assigned user increased by **14.85%**.
- The increase was statistically significant.
- Conversion rate improved by approximately **0.35 percentage points**, but the improvement was not statistically significant.
- Contribution per night order decreased from **₹61.99 to ₹37.26**.
- Contribution per assigned user decreased from **₹40.30 to ₹27.82**.

**AI Recommendation:** Avoid an unrestricted free-delivery rollout. Identify customer segments and cities where additional order volume can generate positive incremental contribution.

**Human Decision:** The CFO and business operations team should review the financial impact and approve any expansion.

### 5. Data Quality and Model Limitations

AI recommendations depend on reliable and representative data.

The analysis must account for:
- Missing or inconsistent records.
- Duplicate orders and refund linkage.
- City and timestamp standardisation.
- Experiment assignment and selection bias.
- Changes in customer behaviour over time.

Statistical significance does not automatically establish long-term business profitability.

### 6. Governance and Monitoring

- Validate input data before analysis.
- Check recommendations against actual business metrics.
- Monitor contribution margin, refund rates and delivery performance.
- Maintain human approval for high-impact decisions.
- Re-evaluate recommendations as new data becomes available.

### 7. Actual Use of AI During This Project

**Where AI helped:**

AI assistance was used during the project for:
- Drafting and debugging Python data-cleaning scripts.
- Structuring SQL queries and business analysis.
- Understanding experiment results and statistical concepts.
- Improving the Streamlit dashboard and chatbot interface.
- Organising business findings and recommendations.

**How AI outputs were checked:**

AI-generated suggestions and results were not accepted blindly. They were checked through:
- Comparing raw and cleaned row counts.
- Auditing exact duplicate rows and repeated order IDs.
- Validating refund linkage with original orders.
- Checking timestamp conversion and IST night classification.
- Cross-checking GMV, AOV and contribution calculations.
- Verifying statistical test results and dashboard metrics against analysis outputs.

**One place where AI needed correction:**

During the data-cleaning process, repeated order IDs needed to be distinguished from exact duplicate rows. Treating every repeated ID as an exact duplicate could have removed valid business records.

A separate duplicate audit was performed. Repeated delivered IDs were checked using normalised timestamps and business values, while exact duplicate rows were handled separately. This helped ensure that records were not removed without validation.

### 8. Final Conclusion

AI was useful in accelerating data analysis, coding, debugging and business interpretation during this project. However, its outputs required independent verification.

AI should act as a decision-support system for Ziptto Night Owl. It can identify opportunities, analyse trends and recommend actions, but final financial, operational and strategic decisions should remain with authorised human stakeholders.