import streamlit as st
import polars as pl
from pathlib import Path
from datetime import datetime
from views.sidebar import sidebar


sidebar()
st.header("案件统计")

# 显示今天日期
today = datetime.now()
st.write(f"今天日期：{today.year}年{today.month:02d}月{today.day:02d}日")

# 年份和月份选择
col1, col2 = st.columns(2)
with col1:
    selected_year = st.selectbox("选择年份", list(range(2024, 2034)), index=1)  # 默认选择2025
with col2:
    selected_month = st.selectbox("选择月份", list(range(1, 13)), index=today.month-1)  # 默认当前月份

# 读取数据文件
total_case_path = Path(__file__).parent.parent / "data" / "案件总表.parquet"
court_status_path = Path(__file__).parent.parent / "data" / "法院跟进状态表.parquet"
repay_plan_path = Path(__file__).parent.parent / "data" / "案件还款计划表.parquet"

try:
    total_df = pl.read_parquet(total_case_path).cast(pl.Utf8)
    court_df = pl.read_parquet(court_status_path).cast(pl.Utf8)
    repay_df = pl.read_parquet(repay_plan_path).cast(pl.Utf8)
except Exception as e:
    st.error(f"读取数据文件失败: {e}")
    st.stop()

# 1. 案件数量统计
st.subheader("案件数量统计")

# 创建案件数量统计数据
case_stats_data = []

# 计算各年份月份的案件数量
for year in range(2024, 2034):
    for month in range(1, 13):
        # 本年案件数量（该年份所有案件）
        year_cases = total_df.filter(
            pl.col("导入时间").str.contains(str(year))
        ).shape[0] if "导入时间" in total_df.columns else 0
        
        # 本月案件数量（该年月的案件）
        month_pattern = f"{year}-{month:02d}"
        current_month_cases = total_df.filter(
            pl.col("导入时间").str.contains(month_pattern)
        ).shape[0] if "导入时间" in total_df.columns else 0
        
        # 上月案件数量
        prev_month = month - 1 if month > 1 else 12
        prev_year = year if month > 1 else year - 1
        prev_month_pattern = f"{prev_year}-{prev_month:02d}"
        prev_month_cases = total_df.filter(
            pl.col("导入时间").str.contains(prev_month_pattern)
        ).shape[0] if "导入时间" in total_df.columns else 0
        
        # 环比增长率
        growth_rate = ((current_month_cases - prev_month_cases) / prev_month_cases * 100) if prev_month_cases > 0 else 0
        
        case_stats_data.append({
            "年份": year,
            "月份": month,
            "本年案件数量": year_cases,
            "上月案件数量": prev_month_cases,
            "本月案件数量": current_month_cases,
            "环比增长率": f"{growth_rate:.2f}%"
        })

# 筛选选中年份月份的数据
filtered_case_stats = [item for item in case_stats_data if item["年份"] == selected_year and item["月份"] == selected_month]
case_stats_df = pl.DataFrame(filtered_case_stats)
st.dataframe(case_stats_df, use_container_width=True)

# 2. 立案比例统计
st.subheader("立案比例统计")

# 创建立案比例统计数据
filing_stats_data = []

for year in range(2024, 2034):
    for month in range(1, 13):
        # 立案数（法院跟进状态表中对应月份的数据量）
        month_pattern = f"{year}-{month:02d}"
        filing_count = court_df.filter(
            pl.col("导入时间").str.contains(month_pattern)
        ).shape[0] if "导入时间" in court_df.columns else 0
        
        # 总案件数
        total_cases = total_df.filter(
            pl.col("导入时间").str.contains(month_pattern)
        ).shape[0] if "导入时间" in total_df.columns else 0
        
        # 立案比例
        filing_ratio = (filing_count / total_cases * 100) if total_cases > 0 else 0
        
        filing_stats_data.append({
            "年份": year,
            "月份": month,
            "立案数": filing_count,
            "立案比例": f"{filing_ratio:.2f}%"
        })

# 筛选选中年份月份的数据
filtered_filing_stats = [item for item in filing_stats_data if item["年份"] == selected_year and item["月份"] == selected_month]
filing_stats_df = pl.DataFrame(filtered_filing_stats)
st.dataframe(filing_stats_df, use_container_width=True)

# 3. 还款意向统计
st.subheader("还款意向统计")

# 创建还款意向统计数据
repay_stats_data = []

for year in range(2024, 2034):
    for month in range(1, 13):
        # 还款数（案件还款计划表中对应月份的数据量）
        month_pattern = f"{year}-{month:02d}"
        repay_count = repay_df.filter(
            pl.col("导入时间").str.contains(month_pattern)
        ).shape[0] if "导入时间" in repay_df.columns else 0
        
        # 总案件数
        total_cases = total_df.filter(
            pl.col("导入时间").str.contains(month_pattern)
        ).shape[0] if "导入时间" in total_df.columns else 0
        
        # 还款比例
        repay_ratio = (repay_count / total_cases * 100) if total_cases > 0 else 0
        
        repay_stats_data.append({
            "年份": year,
            "月份": month,
            "还款数": repay_count,
            "还款比例": f"{repay_ratio:.2f}%"
        })

# 筛选选中年份月份的数据
filtered_repay_stats = [item for item in repay_stats_data if item["年份"] == selected_year and item["月份"] == selected_month]
repay_stats_df = pl.DataFrame(filtered_repay_stats)
st.dataframe(repay_stats_df, use_container_width=True)

# 显示数据概览
st.subheader("数据概览")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("总案件数", total_df.shape[0])
with col2:
    st.metric("法院跟进状态数", court_df.shape[0])
with col3:
    st.metric("还款计划数", repay_df.shape[0])