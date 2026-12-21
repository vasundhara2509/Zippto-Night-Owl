# Zippto Night Owl – AI Judgment and Verification

## 1. Where AI Helped

AI-assisted analysis supported the project in the following areas:

- Data quality investigation and identification of duplicate records.
- Exploring inconsistent city names and timestamp formats.
- Developing Python scripts for cleaning and validation.
- Structuring contribution-margin calculations using the supplied cost assumptions.
- Writing SQL queries for business questions.
- Calculating experiment metrics and statistical significance.
- Building the Streamlit business dashboard.
- Organizing findings into business recommendations.

## 2. How AI Outputs Were Verified

AI-generated suggestions and calculations were not accepted without validation.

The following checks were performed:

1. Compared raw and cleaned row counts.
2. Validated duplicate order IDs and cross-source records.
3. Compared app and legacy timestamp interpretations.
4. Verified refund records against their original orders.
5. Reconciled contribution-margin components against the supplied cost sheet.
6. Checked experiment assignment uniqueness and group balance.
7. Used statistical tests and confidence intervals to assess experiment differences.
8. Compared dashboard metrics against independently generated reports.

## 3. One Error Identified

An initial timestamp conversion treated IST timestamps as UTC when extracting order hours.

This shifted orders into incorrect hour bands and affected contribution-margin analysis.

The issue was identified through a separate timestamp validation script. The timestamps were corrected by converting them to the Asia/Kolkata timezone before extracting hours and dates.

This demonstrated why AI-generated code requires independent validation.

## 4. Important Modelling Assumptions

- App timestamps were interpreted as IST and legacy POS timestamps were converted from UTC to IST.
- Cross-source duplicate order records were resolved after business-field validation.
- Refund records were linked to original orders using their order IDs.
- Refund adjustments were applied to goods gross-margin revenue.
- Fixed night-store costs were allocated across eligible night orders using the documented allocation method.
- Contribution margin is a modelled estimate based on the supplied cost sheet.

## 5. What AI Could Not Decide Independently

AI could assist with code generation and analytical exploration, but business judgment was still required to:

- Decide how duplicate records should be resolved.
- Validate timezone assumptions.
- Interpret refund semantics.
- Select contribution-margin allocation rules.
- Assess whether increased order frequency justified lower customer-level margin.
- Make the final recommendation about free delivery.

## 6. Final Reflection

AI accelerated development and helped structure complex analytical tasks. However, reliable business analysis required data validation, independent calculations, statistical reasoning and human review.

The most important lesson was that an AI-generated result is a starting point for investigation, not proof that the result is correct.