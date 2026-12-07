import pandas as pd
import numpy as np


def load_and_validate_data(filepath: str = "data/European_Bank.csv") -> tuple[pd.DataFrame, dict]:
    """Load dataset, run validation checks, and return cleaned DataFrame + validation report."""
    df = pd.read_csv(filepath)

    # Strip any accidental whitespace from column names
    df.columns = df.columns.str.strip()

    validation_report = {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "duplicate_customer_ids": int(df["CustomerId"].duplicated().sum()),
        "missing_values": df.isnull().sum().to_dict(),
        "binary_check": {
            col: sorted(df[col].dropna().unique().tolist())
            for col in ["HasCrCard", "IsActiveMember", "Exited"]
            if col in df.columns
        },
        "year_values": sorted(df["Year"].unique().tolist()) if "Year" in df.columns else [],
    }

    # Drop non-analytical fields (Surname, and Year if constant)
    cols_to_drop = ["Surname"]
    if "Year" in df.columns and df["Year"].nunique() == 1:
        cols_to_drop.append("Year")

    df_clean = df.drop(columns=[c for c in cols_to_drop if c in df.columns]).copy()

    # Standardize categorical & binary types
    df_clean["Geography"] = df_clean["Geography"].str.strip()
    df_clean["Gender"] = df_clean["Gender"].str.strip()
    for col in ["HasCrCard", "IsActiveMember", "Exited"]:
        df_clean[col] = df_clean[col].astype(int)

    # Create derived segmentation columns
    df_clean = add_customer_segments(df_clean)

    return df_clean, validation_report


def add_customer_segments(df: pd.DataFrame) -> pd.DataFrame:
    """Add the 5 required segmentation dimensions."""
    df = df.copy()

    # 1. Age Segmentation: <30, 30-45, 46-60, 60+
    df["AgeGroup"] = pd.cut(
        df["Age"],
        bins=[0, 29, 45, 60, 120],
        labels=["<30", "30-45", "46-60", "60+"],
    )

    # 2. Credit Score Bands: Low (<580), Medium (580-700), High (>700)
    df["CreditScoreBand"] = pd.cut(
        df["CreditScore"],
        bins=[0, 579, 700, 900],
        labels=["Low (<580)", "Medium (580-700)", "High (>700)"],
    )

    # 3. Tenure Groups: New (0-2), Mid-term (3-6), Long-term (7-10)
    df["TenureGroup"] = pd.cut(
        df["Tenure"],
        bins=[-1, 2, 6, 15],
        labels=["New (0-2 yrs)", "Mid-term (3-6 yrs)", "Long-term (7-10 yrs)"],
    )

    # 4. Balance Segments: Zero-balance, Low-balance (<=100k), High-balance (>100k)
    df["BalanceSegment"] = pd.cut(
        df["Balance"],
        bins=[-1, 0, 100000, float("inf")],
        labels=["Zero-balance", "Low-balance (1-100k)", "High-balance (>100k)"],
    )

    # 5. Activity & High-Value flags for clean reporting
    df["ActivityStatus"] = df["IsActiveMember"].map({1: "Active", 0: "Inactive"})
    df["IsHighValue"] = (df["Balance"] > 100000).astype(int)

    return df