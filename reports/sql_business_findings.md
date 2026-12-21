# Zippto Night Owl – SQL Business Analysis

## 1. Objective

Use SQL to answer 12 business questions covering city performance, order trends, customer behaviour, delivery performance, promotions, refunds and contribution margin.

## 2. Database

Database: SQLite

Tables:
- orders
- orders_with_margin
- customers
- stores
- riders
- experiment_assignment
- cost_rider_by_hour

All queries use the cleaned and deduplicated order dataset where appropriate.

## 3. Key Business Findings

### Q1. City performance
Bengaluru generated the highest delivered GMV at approximately ₹6.07 crore, followed by Mumbai at ₹5.50 crore.

### Q2. Contribution margin by hour
The 06:00–21:59 period generated approximately ₹2.48 crore in contribution margin. The 00:00–03:59 period generated a loss of approximately ₹7.19 lakh.

### Q3. Daily order trends
Daily order volume increased around 28 September 2026 compared with the preceding days. This coincides with the experiment assignment date and should be investigated further.

### Q4. Repeat customers
Among 40,334 customers with delivered orders, 37,611 were repeat customers, representing 93.25%.

### Q5. Store performance
The highest delivered order volumes were recorded by Bengaluru stores, particularly SBEN01, SBEN02 and SBEN03.

### Q6. Late deliveries
Gurugram recorded the highest late-delivery percentage at 32.34%, followed by Hyderabad at 32.24%.

### Q7. Rider performance
Rider RBEN028 had the highest delivered order count among the top 10 riders, with 1,875 orders.

### Q8. Promotion performance
SAVE15 generated 51,673 delivered orders, while NIGHT15 generated 5,317 delivered orders.

### Q9. Order status distribution
Delivered orders represented the largest order category across all four cities. Refund and cancellation records were also observed in every city.

### Q10. Customer frequency
The largest customer segment placed 2–5 delivered orders, followed by customers placing 6–10 orders.

### Q11. Night-enabled store comparison
- Night-enabled stores: ₹76.82 contribution margin per delivered order.
- Non-night-enabled stores: ₹94.47 contribution margin per delivered order.

Night-enabled stores had lower average contribution margin per order in this dataset.

### Q12. Refund-record rate
Bengaluru recorded the highest refund-record rate at 3.21%, followed by Mumbai at 3.15%.

## 4. Business Recommendations

1. Investigate the late-delivery performance in Gurugram and Hyderabad.
2. Review the economics of night-enabled stores.
3. Analyse the effectiveness and profitability of SAVE15 and NIGHT15 promotions.
4. Investigate the increase in order volume around the experiment start date.
5. Monitor repeat-customer behaviour and customer retention.
6. Identify operational improvements to reduce late deliveries and refunds.

## 5. Limitations

- Refund-record rate is calculated relative to delivered order records, not as a customer-level refund probability.
- Repeat-customer percentage includes only customers who placed at least one delivered order.
- The daily order increase around the experiment start date is an observation, not proof that the experiment caused the increase.
- Store margin comparisons are descriptive and do not establish that night enablement caused lower margins.

## 6. Conclusion

The SQL analysis highlights Bengaluru as the highest-GMV city, strong repeat-customer activity, delivery delays across cities and lower average contribution margin at night-enabled stores. These findings provide useful direction for operational and financial decisions.