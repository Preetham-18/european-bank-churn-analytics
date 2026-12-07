from src.data_processor import load_and_validate_data
from src.kpi_engine import compute_core_kpis, segment_churn_summary


def main():
    df, report = load_and_validate_data("data/European_Bank.csv")
    kpis = compute_core_kpis(df)

    print("=" * 60)
    print("1. DATA VALIDATION SUMMARY")
    print("=" * 60)
    print(f"Total Rows: {report['total_rows']} | Columns: {report['total_columns']}")
    print(f"Duplicate CustomerIds: {report['duplicate_customer_ids']}")
    print(f"Missing Values (total): {sum(report['missing_values'].values())}")
    print(f"Binary Columns Check: {report['binary_check']}")
    print(f"Year Values Found: {report['year_values']}")

    print("\n" + "=" * 60)
    print("2. CORE KPIs")
    print("=" * 60)
    print(f"Overall Churn Rate:         {kpis['overall_churn_rate']}% ({kpis['churned_customers']:,} / {kpis['total_customers']:,})")
    print(f"High-Value Churn Ratio:     {kpis['high_value_churn_ratio']}% (Balance > 100k)")
    print(f"Geographic Risk Index:      {kpis['geographic_risk_index']}")
    print(f"Active vs Inactive Churn:   {kpis['active_churn_rate']}% vs {kpis['inactive_churn_rate']}%")
    print(f"Engagement Drop Indicator:  +{kpis['engagement_drop_indicator']}% higher churn for inactive")
    print(f"Total Balance at Risk:      €{kpis['churned_balance']:,.2f} ({kpis['balance_at_risk_pct']}% of total deposits)")

    for col in ["Geography", "AgeGroup", "Gender", "CreditScoreBand", "TenureGroup", "BalanceSegment", "NumOfProducts"]:
        print("\n" + "=" * 60)
        print(f"CHURN BY {col.upper()}")
        print("=" * 60)
        print(segment_churn_summary(df, col).to_string(index=False))


if __name__ == "__main__":
    main()