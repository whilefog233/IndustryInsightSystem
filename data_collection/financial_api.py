# data_collection/financial_api.py
import yfinance as yf
import akshare as ak
import pandas as pd
from typing import List, Dict
from loguru import logger

class FinancialDataCollector:
    def __init__(self):
        pass

    def get_stock_basic_info(self, symbols: List[str]) -> pd.DataFrame:
        """获取A股/港股/美股上市公司基本面数据"""
        data = []
        for symbol in symbols:
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                data.append({
                    'symbol': symbol,
                    'name': info.get('longName', ''),
                    'sector': info.get('sector', ''),
                    'marketCap': info.get('marketCap'),
                    'trailingPE': info.get('trailingPE'),
                    'forwardPE': info.get('forwardPE'),
                    'roe': info.get('returnOnEquity'),
                    'revenueGrowth': info.get('revenueGrowth')
                })
            except Exception as e:
                logger.error(f"获取 {symbol} 财务数据失败: {e}")
        return pd.DataFrame(data)

    def get_ashare_financials(self, code: str) -> pd.DataFrame:
        """使用 akshare 获取A股详细财务报表"""
        try:
            df = ak.stock_financial_analysis_indicator(symbol=code)
            return df
        except Exception as e:
            logger.error(f"获取A股 {code} 财务数据失败: {e}")
            return pd.DataFrame()