# reporting/excel_generator.py
import pandas as pd
from openpyxl import Workbook
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.drawing.image import Image
import os

class ExcelReportGenerator:
    @staticmethod
    def generate(industry_name: str, df: pd.DataFrame, scores: dict, cr5: float, hhi: int, final_score: float):
        wb = Workbook()
        ws = wb.active
        ws.title = "行业洞察报告"

        title = f"{industry_name} 智能投资分析报告（2025年11月）"
        ws.append([title])
        ws.merge_cells(f"A1:F1")
        ws["A1"].font = Font(size=20, bold=True, color="003366")
        ws["A1"].alignment = Alignment(horizontal="center")

        # 关键结论
        ws.append([])
        ws.append(["投资结论", f"综合评分 {final_score:.1f} 分 → {scores['rating']}"])
        ws["B3"].font = Font(size=16, bold=True, color="006600" if final_score>=80 else "D94600")
        ws.append(["CR5 集中度", f"{cr5:.1f}%"])
        ws.append(["HHI 指数", f"{hhi:,}"])
        ws.append(["行业加权ROE", f"{scores.get('industry_roe',0):.2f}%"])
        ws.append(["行业加权毛利率", f"{scores.get('industry_gpm',0):.2f}%"])

        # 公司明细表
        ws.append([])
        ws.append(["公司明细（营收前10）"])
        display_df = df.nlargest(10, "revenue")[["name", "symbol", "revenue", "net_profit", "ROE", "gross_margin"]]
        display_df.loc[:, "revenue"] = (display_df["revenue"]/1e8).round(1).astype(str) + "亿"
        display_df.loc[:, "net_profit"] = (display_df["net_profit"]/1e8).round(1).astype(str) + "亿"
        display_df.loc[:, "ROE"] = display_df["ROE"].round(2)
        display_df.loc[:, "gross_margin"] = display_df["gross_margin"].round(2)
        for r in dataframe_to_rows(display_df.reset_index(drop=True), index=False, header=True):
            ws.append(r)

        # 保存
        os.makedirs("reports", exist_ok=True)
        path = f"reports/{industry_name.replace('&','')}_投资报告.xlsx"
        wb.save(path)
        return path