# data_processing/cleaner.py
import pandas as pd
import numpy as np
from loguru import logger
from typing import List, Tuple, Optional


class DataCleaner:
    """企业级数据清洗核心类，支持缺失值、异常值、重复值统一处理"""

    @staticmethod
    def handle_missing_values(
            df: pd.DataFrame,
            strategy: str = "auto",  # auto, drop, fill_zero, forward_fill, mean, median
            threshold: float = 0.8
    ) -> pd.DataFrame:
        """
        统一缺失值处理策略
        - 缺失率 > threshold 的列直接删除
        - 数值列：中位数填充（抗异常值）
        - 类别列：众数填充或标记为 'Unknown'
        """
        missing_ratio = df.isnull().mean()
        high_missing_cols = missing_ratio[missing_ratio > threshold].index
        if len(high_missing_cols) > 0:
            logger.warning(f"删除高缺失率列（>{threshold * 100}%）: {list(high_missing_cols)}")
            df = df.drop(columns=high_missing_cols)

        for col in df.columns:
            if df[col].isnull().sum() == 0:
                continue

            if strategy == "auto":
                if df[col].dtype in ['float64', 'int64']:
                    df[col] = df[col].fillna(df[col].median())
                else:
                    df[col] = df[col].fillna(df[col].mode().iloc[0] if not df[col].mode().empty else 'Unknown')
            elif strategy == "drop":
                df = df.dropna(subset=[col])
            elif strategy == "fill_zero":
                df[col] = df[col].fillna(0)
            elif strategy == "forward_fill":
                df[col] = df[col].ffill().bfill()

        logger.info(f"缺失值处理完成，剩余缺失率: {df.isnull().mean().max():.2%}")
        return df

    @staticmethod
    def detect_and_handle_outliers_iqr(
            df: pd.DataFrame,
            columns: Optional[List[str]] = None,
            factor: float = 1.5,
            method: str = "cap"  # cap, remove, winsorize
    ) -> pd.DataFrame:
        """IQR 方法检测并处理异常值（适用于财务指标）"""
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns

        for col in columns:
            if col not in df.columns or not np.issubdtype(df[col].dtype, np.number):
                continue
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower = Q1 - factor * IQR
            upper = Q3 + factor * IQR

            outliers = df[(df[col] < lower) | (df[col] > upper)][col]
            if len(outliers) > 0:
                logger.warning(f"{col} 检测到 {len(outliers)} 个异常值（IQR ±{factor}）")

            if method == "remove":
                df = df[(df[col] >= lower) & (df[col] <= upper)]
            elif method == "cap":
                df[col] = df[col].clip(lower, upper)
            elif method == "winsorize":
                from scipy.stats.mstats import winsorize
                df[col] = winsorize(df[col].dropna(), limits=[0.01, 0.01])

        return df