# analytics/growth_model.py
import pandas as pd
import numpy as np
from typing import Literal
from loguru import logger


class IndustryGrowthModel:
    """行业增长与经济周期判断模型"""

    @staticmethod
    def calculate_growth_rates(df: pd.DataFrame, value_col: str = "revenue") -> pd.DataFrame:
        """计算多维度增速（同比、环比、滚动、复合）"""
        df = df.sort_values("date")
        df[f"{value_col}_yoy"] = df[value_col].pct_change(12) * 100  # 同比
        df[f"{value_col}_qoq"] = df[value_col].pct_change(3) * 100  # 环比（季）
        df[f"{value_col}_mom"] = df[value_col].pct_change(1) * 100  # 月环比
        df[f"{value_col}_cagr_3y"] = (df[value_col] / df[value_col].shift(36)) ** (1 / 3) - 1
        df[f"{value_col}_cagr_3y"] *= 100

        # 平滑波动：12个月滚动平均增速
        df[f"{value_col}_yoy_smooth"] = df[f"{value_col}_yoy"].rolling(6).mean()

        logger.info(f"行业增速指标计算完成: {value_col}")
        return df

    @staticmethod
    def detect_cycle_stage(df: pd.DataFrame, yoy_col: str = "revenue_yoy_smooth") -> str:
        """基于增速判断行业所处周期阶段"""
        latest = df[yoy_col].iloc[-1]
        prev = df[yoy_col].iloc[-6] if len(df) > 6 else latest

        if latest > 15 and prev > 0:
            return "高速扩张"
        elif 8 < latest <= 15 and prev > 0:
            return "稳定增长"
        elif 0 < latest <= 8:
            return "低速增长"
        elif -5 <= latest <= 0:
            return "增速放缓"
        elif latest < -5:
            return "衰退"
        else:
            return "未知"