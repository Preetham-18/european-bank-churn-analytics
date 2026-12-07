import pandas as pd


def compute_core_kpis(df: pd.DataFrame) -> dict:
    """Calculate the 5 core project KPIs plus financial risk metrics."""
    total_customers = len(df)
    churned_customers = int(df["Exited"].sum())
    overall_churn_rate = (churned_customers / total_customers) * 100 if total_customers else 0.0

    # High-Value Churn Ratio (Balance > 100k)
    hv_df = df[df["IsHighValue"] == 1]
    hv_churn_rate = (hv_df["Exited"].mean() * 100) if len(hv_df) else 0.0

    # Geographic Risk Index (Region Churn Rate / Overall Churn Rate)
    geo_churn = df.groupby("Geography", observed=False)["Exited"].mean() * 100
    geo_risk_index = (geo_churn / overall_churn_rate).round(2).to_dict() if overall_churn_rate else {}

    # Engagement Drop Indicator (Inactive Churn Rate - Active Churn Rate)
    active_churn = df[df["IsActiveMember"] == 1]["Exited"].mean() * 100
    inactive_churn = df[df["IsActiveMember"] == 0]["Exited"].mean() * 100
    engagement_drop = inactive_churn - active_churn

    # Financial / Balance Exposure
    total_balance = df["Balance"].sum()
    churned_balance = df[df["Exited"] == 1]["Balance"].sum()
    balance_at_risk_pct = (churned_balance / total_balance * 100) if total_balance else 0.0

    return {
        "total_customers": total_customers,
        "churned_customers": churned_customers,
        "retained_customers": total_customers - churned_customers,
        "overall_churn_rate": round(overall_churn_rate, 2),
        "high_value_churn_ratio": round(hv_churn_rate, 2),
        "geographic_risk_index": geo_risk_index,
        "active_churn_rate": round(active_churn, 2),
        "inactive_churn_rate": round(inactive_churn, 2),
        "engagement_drop_indicator": round(engagement_drop, 2),
        "total_balance": round(total_balance, 2),
        "churned_balance": round(churned_balance, 2),
        "balance_at_risk_pct": round(balance_at_risk_pct, 2),
    }


def segment_churn_summary(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """Return customer count, churned count, churn rate %, and share of total churn %."""
    total_churned = df["Exited"].sum()
    summary = (
        df.groupby(group_col, observed=False)
        .agg(
            Total_Customers=("CustomerId", "count"),
            Churned_Customers=("Exited", "sum"),
            Avg_Balance=("Balance", "mean"),
            Avg_Salary=("EstimatedSalary", "mean"),
        )
        .reset_index()
    )
    summary["Churn_Rate_%"] = (summary["Churned_Customers"] / summary["Total_Customers"] * 100).round(2)
    summary["Share_of_Total_Churn_%"] = (
        (summary["Churned_Customers"] / total_churned * 100).round(2) if total_churned else 0.0
    )
    summary["Avg_Balance"] = summary["Avg_Balance"].round(2)
    summary["Avg_Salary"] = summary["Avg_Salary"].round(2)
    return summary