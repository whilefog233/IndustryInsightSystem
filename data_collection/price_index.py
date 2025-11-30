# data_collection/price_index.py
import akshare as ak
import pandas as pd

class PriceIndexCollector:
    def get_cpi_ppi(self) -> pd.DataFrame:
        cpi = ak.macro_china_cpi()
        ppi = ak.macro_china_ppi()
        return pd.merge(cpi, ppi, on='month', suffixes=('_CPI', '_PPI'))