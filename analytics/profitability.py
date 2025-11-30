# analytics/profitability.py
import pandas as pd


class ProfitabilityAnalyzer:
    """企业与行业盈利能力分析"""

    @staticmethod
    def calculate_key_ratios(df: pd.DataFrame) -> pd.DataFrame:
        """统一计算核心盈利能力指标"""
        df["gross_margin"] = (df["gross_profit"] / df["revenue"]) * 100
        df["net_margin"] = (df["net_profit"] / df["revenue"]) * 100
        df["ROE"] = (df["net_profit"] / df["shareholder_equity"]) * 100
        df["ROA"] = (df["net_profit"] / df["total_assets"]) * 100
        df["asset_turnover"] = df["revenue"] / df["total_assets"]
        return df

    @staticmethod
    def industry_average(df: pd.DataFrame, metrics: list) -> dict:
        """返回行业加权平均盈利指标"""
        total_revenue = df["revenue"].sum()
        weighted = {}
        for m in metrics:
            weighted[f"industry_{m}"] = (df[m] * df["revenue"]).sum() / total_revenue
        return weighted