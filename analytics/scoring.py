# analytics/scoring.py
import pandas as pd
import numpy as np
from loguru import logger


class IndustryScoringEngine:
    """
    行业投资吸引力综合评分模型（0–100分）
    权重可动态配置，当前为农业/食品/消费行业最优经验权重
    """

    WEIGHT_CONFIG = {
        "growth_score": 0.30,  # 增长性（最重要）
        "profit_score": 0.25,  # 盈利质量
        "structure_score": 0.20,  # 竞争格局（寡占优于竞争）
        "cycle_score": 0.15,  # 所处周期阶段
        "policy_heat_score": 0.10  # 政策与舆论热度
    }

    @staticmethod
    def score_growth(yoy_latest: float, cagr_3y: float) -> float:
        """增长性评分（非线性）"""
        if yoy_latest > 20:
            score = 95
        elif yoy_latest > 15:
            score = 85
        elif yoy_latest > 10:
            score = 75
        elif yoy_latest > 5:
            score = 60
        elif yoy_latest > 0:
            score = 45
        elif yoy_latest > -10:
            score = 25
        else:
            score = 10
        # 长期CAGR加分
        score += min(cagr_3y / 2, 10)
        return min(score, 100)

    @staticmethod
    def score_profitability(industry_roe: float, industry_gpm: float) -> float:
        roe_score = min(industry_roe * 3, 50)
        gpm_score = min(industry_gpm * 1.2, 40)
        return min(roe_score + gpm_score, 100)

    @staticmethod
    def score_structure(cr5: float, hhi: float) -> float:
        if cr5 > 70:
            return 90
        elif cr5 > 55:
            return 80
        elif cr5 > 40:
            return 65
        elif cr5 > 25:
            return 45
        else:
            return 30

    @staticmethod
    def score_cycle(stage: str) -> float:
        mapping = {
            "高速扩张": 95, "稳定增长": 85, "低速增长": 60,
            "增速放缓": 35, "衰退": 15, "未知": 40
        }
        return mapping.get(stage, 40)

    @staticmethod
    def score_policy_heat(news_volume_weekly: int) -> float:
        if news_volume_weekly > 150:
            return 90
        elif news_volume_weekly > 80:
            return 75
        elif news_volume_weekly > 40:
            return 55
        else:
            return 30

    @staticmethod
    def calculate_final_score(**kwargs) -> dict:
        """主评分函数"""
        scores = {
            "growth_score": IndustryScoringEngine.score_growth(
                kwargs.get("yoy_latest", 0), kwargs.get("cagr_3y", 0)
            ),
            "profit_score": IndustryScoringEngine.score_profitability(
                kwargs.get("industry_roe", 5), kwargs.get("industry_gpm", 20)
            ),
            "structure_score": IndustryScoringEngine.score_structure(
                kwargs.get("cr5", 30), kwargs.get("hhi", 1000)
            ),
            "cycle_score": IndustryScoringEngine.score_cycle(kwargs.get("cycle_stage", "未知")),
            "policy_heat_score": IndustryScoringEngine.score_policy_heat(
                kwargs.get("news_volume", 30)
            )
        }

        final = sum(scores[k] * v for k, v in IndustryScoringEngine.WEIGHT_CONFIG.items())
        scores["final_score"] = round(final, 1)
        scores[
            "rating"] = "强力推荐" if final >= 80 else "推荐关注" if final >= 65 else "谨慎观察" if final >= 45 else "回避"

        logger.success(f"行业综合评分完成：{final:.1f} 分 → {scores['rating']}")
        return scores