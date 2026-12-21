# Zippto Night Owl – Contribution Margin Findings

## 1. Objective

Analyse contribution margin across four Indian cities and different hour bands to identify profitable and loss-making operating periods.

## 2. Data and Methodology

- Source: Cleaned and deduplicated orders dataset.
- Delivered orders analysed: 317,851.
- Cities: Bengaluru, Mumbai, Gurugram and Hyderabad.
- Timestamps converted to Indian Standard Time (IST).
- Gross margin on goods: 22%.
- Packaging cost: ₹7 per delivered order.
- Rider cost: Based on the supplied hourly rider cost sheet.
- Night store cost: ₹2,300 per night-enabled store-night.

**Calculation:**

Net Revenue = (GMV − Discount) × 22% + Delivery Fee − Refund Revenue Adjustment

Contribution Margin = Net Revenue − Rider Cost − Packaging Cost − Allocated Night Store Cost

## 3. Key Findings

### 3.1 Operating hours

- 00:00–03:59: 29,422 delivered orders.
- 04:00–05:59: No delivered orders.
- 06:00–21:59: Main operating period with positive contribution margin.
- 22:00–23:59: Positive contribution margin across all four cities.

### 3.2 Loss-making period

The 00:00–03:59 period generated negative contribution margin in all four cities:

- Bengaluru: -₹49,010.74
- Gurugram: -₹281,218.72
- Hyderabad: -₹277,103.88
- Mumbai: -₹111,950.48

Total contribution margin for this period: **-₹719,283.82**

### 3.3 Profitable periods

The 06:00–21:59 and 22:00–23:59 periods generated positive contribution margin across all four cities.

The main operating period, 06:00–21:59, produced the strongest overall contribution.

## 4. Business Recommendations

1. Review the economics of midnight operations, particularly in Gurugram and Hyderabad.
2. Evaluate night-store staffing and operating costs.
3. Investigate opportunities to improve midnight order volume and average order value.
4. Maintain focus on the profitable daytime and evening operating periods.
5. Monitor contribution margin per order by city and hour band before making operational changes.

## 5. Assumptions and Limitations

- Refund records were linked to their original delivered orders using the refund order ID.
- Refund amounts were treated as reductions in goods revenue at the 22% gross margin rate.
- Refund records were not counted as additional orders.
- Fixed night-store cost was allocated across delivered orders at each night-enabled store for each date.
- No separate delivery-fee refund adjustment was applied because refund records contained zero delivery fee.
- The 04:00–05:59 band had no delivered orders in the analysed dataset.
- Results are based on the supplied dataset and cost assumptions.

## 6. Conclusion

The analysis identifies 00:00–03:59 as a loss-making operating period, while the later morning, daytime and evening periods generate positive contribution margin. Zippto should investigate the economics of overnight operations and use city-level contribution margin monitoring to guide operating decisions.