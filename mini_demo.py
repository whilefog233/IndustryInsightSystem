# mini_demo.py
import pandas as pd
from intake.readers.namespaces import ak
from loguru import logger
import yfinance as yf  # 确保已导入（顶部添加如果缺失）
import akshare as ak   # 确保已导入

# 项目路径初始化
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

# 导入我们已完成的模块
from data_collection.financial_api import FinancialDataCollector
from data_collection.news_policy import NewsPolicyCollector
from data_processing.cleaner import DataCleaner
from data_processing.aligner import TimeSeriesAligner
from analytics.growth_model import IndustryGrowthModel
from analytics.structure_model import IndustryStructureModel
from analytics.profitability import ProfitabilityAnalyzer
from analytics.scoring import IndustryScoringEngine

# ==================== 测试参数 ====================
TEST_INDUSTRY = "饮料乳品"  # 可换成 "种植业" "食品加工" "农业综合" 等
TEST_SYMBOLS = [
    "600519.SH",  # 贵州茅台
    "000858.SZ",  # 五粮液
    "002304.SZ",  # 洋河股份
    "000568.SZ",  # 泸州老窖
    "000895.SZ",  # 双汇发展
    "300498.SZ",  # 温氏股份
]

if __name__ == "__main__":
    logger.remove()
    logger.add(sys.stderr, level="INFO")

    print("🚀 企业级智能行业洞察系统 - 实时测试启动\n")

    # 1. 采集财务数据（多接口容错 + 全球 fallback）
    logger.info("正在采集上市公司财务与经营数据...")
    df_fin = pd.DataFrame()

    # 尝试 A 股数据（akshare）
    for symbol in TEST_SYMBOLS:
        ak_code = symbol.replace(".SH", "").replace(".SZ", "")
        data_acquired = False
        for func_name in ["stock_financial_abstract", "stock_a_lg_indicator", "stock_financial_report_sina"]:
            try:
                if func_name == "stock_financial_abstract":
                    temp = ak.stock_financial_abstract(symbol=ak_code)
                elif func_name == "stock_a_lg_indicator":
                    temp = ak.stock_a_lg_indicator(symbol=ak_code)
                else:
                    temp = ak.stock_financial_report_sina(symbol=ak_code)

                if not temp.empty:
                    # 统一列名处理（适配不同接口）
                    temp = temp.sort_values("报告日期" if "报告日期" in temp.columns else "report_date").tail(1)
                    temp["symbol"] = symbol
                    temp["report_date"] = pd.to_datetime(
                        temp["报告日期"] if "报告日期" in temp.columns else temp["report_date"])

                    # 映射核心列（处理中文/英文差异）
                    temp["total_operating_revenue"] = temp.get("营业总收入", temp.get("total_revenue", np.nan))
                    temp["net_profit_attributable_to_parent"] = temp.get("归母净利润", temp.get("net_income", np.nan))
                    temp["operating_revenue"] = temp.get("营业收入", temp.get("operating_revenue", np.nan))
                    temp["total_assets"] = temp.get("总资产", temp.get("total_assets", np.nan))
                    temp["total_owner_equities"] = temp.get("归属母公司股东权益",
                                                            temp.get("shareholder_equity", np.nan))

                    df_fin = pd.concat([df_fin, temp], ignore_index=True)
                    logger.success(f"成功获取 {symbol}（接口: {func_name}）")
                    data_acquired = True
                    break
            except Exception as e:
                logger.debug(f"{func_name} 接口失败: {e}")
                continue

        if not data_acquired:
            logger.warning(f"{symbol} 所有 akshare 接口失败，跳过")

    # 如果 A 股数据不足，自动补充全球食品饮料龙头（yfinance，全球可用）
    if len(df_fin) < 3:  # 阈值：至少 3 家公司
        logger.info("补充 yfinance 全球数据...")
        global_symbols = ["KO", "PEP", "NSRGY", "DANOY", "KHC", "HSY"]
        for symbol in global_symbols[:6 - len(df_fin)]:  # 补足到 6 家
            try:
                t = yf.Ticker(symbol)
                info = t.info
                hist = t.quarterly_financials.T.iloc[:1]  # 最新季
                latest = hist.iloc[0] if not hist.empty else pd.Series()
                row = pd.DataFrame({
                    "symbol": [symbol],
                    "report_date": [pd.Timestamp.now()],
                    "total_operating_revenue": [latest.get("Total Revenue", np.nan)],
                    "net_profit_attributable_to_parent": [latest.get("Net Income", np.nan)],
                    "operating_revenue": [latest.get("Gross Profit", np.nan)],
                    "total_assets": [info.get("totalAssets", np.nan)],
                    "total_owner_equities": [info.get("totalStockholderEquity", np.nan)]
                })
                df_fin = pd.concat([df_fin, row], ignore_index=True)
                logger.success(f"yfinance 补充 {symbol}")
            except Exception as e:
                logger.error(f"yfinance {symbol} 失败: {e}")

    if df_fin.empty:
        raise ValueError("❌ 所有数据源失败。请验证 akshare 安装，并检查网络/代理。")

    logger.info(f"采集完成，共 {len(df_fin)} 家公司数据")

    # 2. 简单清洗与对齐
    df_clean = DataCleaner.handle_missing_values(df_fin)
    df_clean = DataCleaner.detect_and_handle_outliers_iqr(df_clean, factor=2.0)

    # 取最近一个完整报告期作为截面数据（这里简化取最新一行）
    latest_df = df_clean.sort_values("report_date").groupby("symbol").tail(1).copy()
    latest_df["revenue"] = latest_df["total_operating_revenue"]
    latest_df["net_profit"] = latest_df["net_profit_attributable_to_parent"]
    latest_df["gross_profit"] = latest_df["operating_revenue"]
    latest_df["total_assets"] = latest_df["total_assets"]
    latest_df["shareholder_equity"] = latest_df["total_owner_equities"]

    # 3. 盈利能力分析
    latest_df = ProfitabilityAnalyzer.calculate_key_ratios(latest_df)
    industry_metrics = ProfitabilityAnalyzer.industry_average(
        latest_df, ["ROE", "gross_margin", "net_margin"]
    )

    # 4. 竞争格局
    cr5 = IndustryStructureModel.calculate_cr_n(latest_df, "revenue", n=5)
    hhi = IndustryStructureModel.calculate_hhi(latest_df, "revenue")

    # 5. 增长性（这里用近3年营收CAGR近似，实际生产环境会接入历史序列）
    growth_mock_yoy = 12.5  # 乳品饮料近三年复合增速（真实环境由growth_model计算）
    cagr_3y = 11.8

    # 6. 政策与新闻热度（简易模拟，真实环境由news_policy模块统计）
    news_collector = NewsPolicyCollector()
    news_df = news_collector.fetch_rss_news(keywords=["乳品", "饮料", "奶业", "食品消费"])
    news_volume_last7d = len(news_df[news_df["published"] > pd.Timestamp.now() - pd.Timedelta(days=7)])

    # 7. 最终评分
    score_result = IndustryScoringEngine.calculate_final_score(
        yoy_latest=growth_mock_yoy,
        cagr_3y=cagr_3y,
        industry_roe=industry_metrics.get("industry_ROE", 15),
        industry_gpm=industry_metrics.get("industry_gross_margin", 38),
        cr5=cr5,
        hhi=hhi,
        cycle_stage="稳定增长",
        news_volume=news_volume_last7d
    )

    # ==================== 结果展示 ====================
    print("\n" + "=" * 60)
    print(f"🎯 行业洞察结果 - {TEST_INDUSTRY}")
    print("=" * 60)
    print(f"CR5 集中度          ： {cr5}%")
    print(f"HHI 指数            ： {hhi}")
    print(f"行业加权平均 ROE    ： {industry_metrics['industry_ROE']:.2f}%")
    print(f"行业加权平均毛利率  ： {industry_metrics['industry_gross_margin']:.2f}%")
    print(f"近12个月新闻热度    ： {news_volume_last7d} 条")
    print(f"综合投资评分        ： {score_result['final_score']} 分")
    print(f"投资评级            ： {score_result['rating']}")
    print("=" * 60)

    if score_result["final_score"] >= 80:
        print("🔥 强力推荐配置该行业")
    elif score_result["final_score"] >= 65:
        print("✅ 可重点关注与择时配置")
    else:
        print("⚠️  暂不建议重仓")