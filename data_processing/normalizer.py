# data_processing/normalizer.py
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from loguru import logger
from typing import List


class DataNormalizer:
    """数据标准化与归一化（支持跨周期、跨公司比较）"""

    @staticmethod
    def z_score_normalize(df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
        """Z-Score 标准化（均值0，标准差1）"""
        scaler = StandardScaler()
        df[columns] = scaler.fit_transform(df[columns].fillna(0))
        logger.info(f"Z-Score 标准化完成: {columns}")
        return df

    @staticmethod
    def min_max_normalize(df: pd.DataFrame, columns: List[str], feature_range=(0, 100)) -> pd.DataFrame:
        """归一化到指定区间，常用于评分模型"""
        scaler = MinMaxScaler(feature_range=feature_range)
        df[columns] = scaler.fit_transform(df[columns])
        logger.info(f"Min-Max 归一化到 {feature_range}: {columns}")
        return df

    @staticmethod
    def percentage_change_normalize(df: pd.DataFrame, columns: List[str], periods: int = 4) -> pd.DataFrame:
        """转换为同比/环比增长率（消除量纲差异）"""
        for col in columns:
            df[f"{col}_yoy"] = df[col].pct_change(periods=periods) * 100
            df[f"{col}_qoq"] = df[col].pct_change(periods=1) * 100
        logger.info(f"增长率指标已生成（YoY/QoQ）: {columns}")
        return df