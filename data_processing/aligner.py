# data_processing/aligner.py
import pandas as pd
from loguru import logger
from typing import Literal
from typing import List, Literal


class TimeSeriesAligner:
    """时间序列对齐核心类（企业级报表必须按自然周/月/季对齐）"""

    @staticmethod
    def align_to_period(
            df: pd.DataFrame,
            date_col: str = "date",
            period: Literal["W", "M", "Q", "Y"] = "M",
            method: Literal["last", "sum", "mean"] = "last"
    ) -> pd.DataFrame:
        """
        将不规则时间序列对齐到标准周期
        - 价格/指数：last（收盘价）
        - 营收/利润：sum（累计值）
        - 比率类（如ROE）：mean 或 last
        """
        df[date_col] = pd.to_datetime(df[date_col])
        df = df.sort_values(date_col)

        df.set_index(date_col, inplace=True)

        if method == "sum":
            aligned = df.resample(period).sum()
        elif method == "mean":
            aligned = df.resample(period).mean()
        else:  # last
            aligned = df.resample(period).last()

        aligned = aligned.reset_index()
        logger.info(f"时间序列已对齐到 {period}（方法: {method}），数据量: {len(aligned)}")
        return aligned

    @staticmethod
    def align_multiple_dfs(
            dfs: List[pd.DataFrame],
            date_col: str = "date",
            on_columns: List[str] = None
    ) -> pd.DataFrame:
        """多源数据时间对齐合并（财务 + 宏观 + 新闻热度）"""
        if on_columns is None:
            on_columns = [date_col]

        base_df = dfs[0].copy()
        for df in dfs[1:]:
            base_df = pd.merge(base_df, df, on=on_columns, how="outer")

        base_df = base_df.sort_values(date_col).reset_index(drop=True)
        logger.success(f"多源数据对齐合并完成，共 {len(base_df)} 行")
        return base_df