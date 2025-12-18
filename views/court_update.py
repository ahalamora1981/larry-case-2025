import time
import streamlit as st
import polars as pl
from loguru import logger
from pathlib import Path
from collections import Counter
from views.sidebar import sidebar


sidebar()
st.header("法院跟进状态更新")

def validate_combinations(total_df: pl.DataFrame, update_df: pl.DataFrame) -> pl.DataFrame:
    # 提取两列的唯一组合（避免重复统计）
    total_combinations = total_df.select(["用户名", "listing_id\n（必填）"])
    update_combinations = update_df.select(["用户名", "listing_id\n（必填）"])
    
    # 使用 anti join 找出 update_df 中存在但 total_df 中不存在的组合
    invalid_combinations = update_combinations.join(
        total_combinations,
        on=["用户名", "listing_id\n（必填）"],
        how="anti"
    )
    
    # 统计无效组合数量
    return invalid_combinations

def validate_combinations(total_df: pl.DataFrame, update_df: pl.DataFrame) -> pl.DataFrame:
    # 提取两列的唯一组合（避免重复统计）
    total_combinations = total_df.select(["用户名", "listing_id\n（必填）"])
    update_combinations = update_df.select(["用户名", "listing_id\n（必填）"])
    
    # 使用 anti join 找出 update_df 中存在但 total_df 中不存在的组合
    invalid_combinations = update_combinations.join(
        total_combinations,
        on=["用户名", "listing_id\n（必填）"],
        how="anti"
    )
    
    # 统计无效组合数量
    return invalid_combinations

def update_court(total_df: pl.DataFrame, update_df: pl.DataFrame) -> pl.DataFrame:
    """简化版本的更新函数"""
    key_columns = ["用户名", "listing_id\n（必填）"]
    preserve_columns = ["导入时间"]
    
    # 保留导入时间的更新数据
    update_with_preserve = update_df.join(
        total_df.select(key_columns + preserve_columns),
        on=key_columns,
        how="left"
    )

    update_with_preserve = update_with_preserve.select(total_df.columns)
    
    # 获取不需要更新的行并合并
    result_df = pl.concat([
        update_with_preserve,  # 更新的行
        total_df.join(update_df.select(key_columns), on=key_columns, how="anti")  # 未更新的行
    ], how="vertical")
    
    return result_df

total_court_path = Path(__file__).parent.parent / "data" / "法院跟进状态表.parquet"
total_df = pl.read_parquet(total_court_path).cast(pl.Utf8)

# 获取法院跟进状态表中"导入时间"所有的唯一值
unique_import_dates = total_df["导入时间"].unique().to_list()
unique_import_dates.sort(reverse=True)

selected_date = st.selectbox("导入时间", unique_import_dates)
selected_date_df = total_df.filter(pl.col("导入时间") == selected_date)

st.write("已选择法院跟进状态 ", selected_date_df.shape[0])
st.dataframe(selected_date_df)

update_excel = st.file_uploader(
    "请上传法院跟进状态导入文件",
    type=["xlsx"],
    key="update_excel",
    help="请上传法院跟进状态导入文件，文件格式为xlsx",
)

if update_excel:
    update_df = pl.read_excel(update_excel).cast(pl.Utf8)

    # 验证导入文件列名必须全部包含于已导入法院列名中 
    counter_total = Counter(total_df.columns)
    counter_update = Counter(update_df.columns)

    invalid_columns = list(counter_update.keys() - counter_total.keys())

    if not invalid_columns:
        st.write("待更新法院跟进状态: 数量 ", update_df.shape[0])
        st.dataframe(update_df)
    else:
        st.error(f"待更新法院跟进状态存在非法列名: {', '.join(invalid_columns)}")

    # 验证导入文件中"用户名"和"listing_id\n（必填）"的组合是否已存在
    invalid_combinations = validate_combinations(total_df, update_df)
    if invalid_combinations.shape[0] > 0:
        st.error(f"待更新法院跟进状态中有 {invalid_combinations.shape[0]} 条非法（用户名 + listing_id\n（必填））组合")
        st.dataframe(invalid_combinations)

valid_update = bool(update_excel) and not bool(invalid_columns) and invalid_combinations.shape[0] == 0

if valid_update:
    st.success("待更新法院跟进状态验证通过")

if st.button(
    "更新法院跟进状态",
    use_container_width=True,
    key="update_button",
    disabled=not valid_update,
):
    try:
        total_df = update_court(total_df, update_df)
        total_df.cast(pl.Utf8).write_parquet(total_court_path, compression="snappy")

        st.success(f"成功更新 {update_df.shape[0]} 条法院跟进状态") 
        time.sleep(3)
        st.rerun()
    except Exception as e:
        st.error(f"更新失败: {e}")
        logger.error(f"更新失败: {e}")
