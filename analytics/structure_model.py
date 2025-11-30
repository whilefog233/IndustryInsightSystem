# analytics/structure_model.py
import pandas as pd
import numpy as np
from loguru import logger


class IndustryStructureModel:
    """竞争格局与集中度分析（赫芬达尔-赫希曼指数 HHI + CRn）"""

    @staticmethod
    def calculate_cr_n(df: pd.DataFrame, value_col: str, n: int = 5) -> float:
        """计算 CRn 集中度（前n家市占率合计）"""
        total = df[value_col].sum()
        top_n = df.sort_values(value_col, ascending=False).head(n)[value_col].sum()
        cr_n = top_n / total * 100
        logger.info(f"CR{n} = {cr_n:.2f}%")
        return round(cr_n, 2)

    @staticmethod
    def calculate_hhi(df: pd.DataFrame, value_col: str) -> float:
        """计算 HHI 指数（越接近10000越垄断）"""
        df["market_share"] = df[value_col] / df[value_col].sum() * 100
        hhi = (df["market_share"] ** 2).sum()
        logger.info(f"HHI = {hhi:.0f}")
        return round(hhi, 0)

    @staticmethod
    def get_competition_level(cr5: float, hhi: float) -> str:
        """根据中国反垄断法与国际惯例判断竞争类型"""
        if cr5 >= 75 or hhi >= 3000:
            return "高度寡占"
        elif cr5 >= 50 or hhi >= 1800:
            return "中度寡占"
        elif cr5 >= 30:
            return "低度寡占"
        else:
            return "竞争型"