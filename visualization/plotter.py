# visualization/plotter.py   ← 完整可运行版（已修复所有引用）
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from typing import Dict

class IndustryDashboard:
    @staticmethod
    def create_radar_chart(scores: Dict[str, float], industry_name: str = "高端白酒与饮料乳品"):
        categories = ['增长性', '盈利质量', '竞争格局', '行业周期', '政策热度']
        values = [
            scores["growth_score"],
            scores["profit_score"],
            scores["structure_score"],
            scores["cycle_score"],
            scores["policy_heat_score"]
        ]
        values += values[:1]

        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=categories + [categories[0]],
            fill='toself',
            name=industry_name,
            line_color='deepskyblue',
            fillcolor='rgba(0, 191, 255, 0.4)',
        ))

        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
            showlegend=False,
            title=f"{industry_name} 投资吸引力雷达图",
            height=500,
            font=dict(size=14)
        )
        return fig

    @staticmethod
    def create_gauge_chart(final_score: float, industry_name: str):
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=final_score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': f"{industry_name}<br>综合投资评分", 'font': {'size': 24}},
            delta={'reference': 80},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 45], 'color': 'red'},
                    {'range': [45, 65], 'color': 'orange'},
                    {'range': [65, 80], 'color': 'yellow'},
                    {'range': [80, 100], 'color': 'green'}
                ],
                'threshold': {'line': {'color': "red", 'width': 6}, 'value': 80}
            }))

        fig.update_layout(height=500, font={'size': 18})
        return fig

    @staticmethod
    def create_market_share_chart(df: pd.DataFrame):
        top10 = df.nlargest(10, "revenue").copy()
        top10["name"] = top10["name"].fillna(top10["symbol"])
        fig = px.pie(top10, values='revenue', names='name',
                     title="行业营收市场份额（前10名）",
                     color_discrete_sequence=px.colors.sequential.Blues_r)
        fig.update_traces(textposition='inside', textinfo='percent+label')
        fig.update_layout(height=500)
        return fig

    @staticmethod
    def show_all_charts(scores: Dict, df: pd.DataFrame, industry_name: str = "高端白酒与饮料乳品"):
        radar = IndustryDashboard.create_radar_chart(scores, industry_name)
        gauge = IndustryDashboard.create_gauge_chart(scores["final_score"], industry_name)
        share = IndustryDashboard.create_market_share_chart(df)

        # 五维得分柱状图
        _data = [
            ["增长性", scores["growth_score"]],
            ["盈利质量", scores["profit_score"]],
            ["竞争格局", scores["structure_score"]],
            ["行业周期", scores["cycle_score"]],
            ["政策热度", scores["policy_heat_score"]],
        ]
        score_df = pd.DataFrame(_data, columns=["维度", "得分"])

        bar = px.bar(score_df, x="维度", y="得分", range_y=[0,100],
                     title="投资吸引力五维得分明细", text="得分",
                     color="得分", color_continuous_scale="Blues")
        bar.update_traces(texttemplate='%{text:.1f}', textposition='outside')

        # 一键弹出四个图
        radar.show()
        gauge.show()
        share.show()
        bar.show()