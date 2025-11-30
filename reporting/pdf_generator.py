# reporting/pdf_generator.py
from weasyprint import HTML
from jinja2 import Environment, FileSystemLoader
import os
from datetime import datetime

class PDFReportGenerator:
    @staticmethod
    def generate(industry_name: str, scores: dict, cr5: float, hhi: int, final_score: float, image_paths: list):
        env = Environment(loader=FileSystemLoader('.'))
        template = env.from_string("""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body { font-family: "Microsoft YaHei", sans-serif; margin: 40px; line-height: 1.6; }
                h1 { color: #003366; text-align: center; }
                h2 { color: #005577; border-bottom: 2px solid #005577; padding-bottom: 8px; }
                .highlight { background: #e6f7ff; padding: 20px; border-radius: 10px; font-size: 18px; }
                .score { font-size: 60px; font-weight: bold; color: #006600; }
                img { width: 100%; margin: 20px 0; }
                .footer { text-align: center; margin-top: 60px; color: #666; }
            </style>
        </head>
        <body>
            <h1>{{ industry_name }}<br>智能行业洞察与投资辅助报告</h1>
            <p style="text-align:center;">报告日期：{{ date }}</p>

            <div class="highlight">
                <p>综合投资评分：<span class="score">{{ "%.1f"|format(final_score) }}</span> 分</p>
                <p style="font-size:24px; margin:10px 0;"><b>{{ rating }}</b></p>
                <p>CR5 = {{ "%.1f"|format(cr5) }}%　　HHI = {{ hhi }}　　行业ROE = {{ "%.2f"|format(industry_roe) }}%</p>
            </div>

            <h2>一、投资吸引力雷达图</h2>
            <img src="{{ image_paths[0] }}">

            <h2>二、综合评分仪表盘</h2>
            <img src="{{ image_paths[1] }}">

            <h2>三、市场份额格局</h2>
            <img src="{{ image_paths[2] }}">

            <h2>四、五维得分明细</h2>
            <img src="{{ image_paths[3] }}">

            <div class="footer">
                <p>企业级智能行业洞察系统｜自动生成｜内部使用</p>
            </div>
        </body>
        </html>
        """)

        html = template.render(
            industry_name=industry_name,
            final_score=final_score,
            rating=scores["rating"],
            cr5=cr5, hhi=hhi,
            industry_roe=scores.get("industry_roe",0),
            date=datetime.now().strftime("%Y年%m月%d日"),
            image_paths=image_paths
        )

        os.makedirs("reports", exist_ok=True)
        pdf_path = f"reports/{industry_name.replace('&','')}_投资报告.pdf"
        HTML(string=html).write_pdf(pdf_path, present=True)
        return pdf_path