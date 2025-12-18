import time
import streamlit as st
import polars as pl
from loguru import logger
from pathlib import Path
from collections import Counter
from views.sidebar import sidebar


sidebar()
st.header("法院跟进状态导入")

total_court_path = Path(__file__).parent.parent / "data" / "法院跟进状态表.parquet"
total_df = pl.read_parquet(total_court_path).cast(pl.Utf8)

# 获取法院跟进状态表中"导入时间"所有的唯一值
unique_import_dates = total_df["导入时间"].unique().to_list()
unique_import_dates.sort(reverse=True)

date_selected = st.selectbox("导入时间", unique_import_dates)

if date_selected is not None:
    date_selected_df = total_df.filter(pl.col("导入时间") == date_selected)
else:
    date_selected_df = total_df

st.write("已选择法院跟进状态 ", date_selected_df.shape[0])
st.dataframe(date_selected_df)

import_excel = st.file_uploader(
    "请上传法院跟进状态导入文件",
    type=["xlsx"],
    key="import_excel",
    help="请上传法院跟进状态导入文件，文件格式为xlsx",
)

if import_excel:
    import_df = pl.read_excel(import_excel).cast(pl.Utf8)

    # 验证导入文件列名必须全部包含于已导入法院跟进状态列名中
    counter_total = Counter(total_df.columns)
    counter_import = Counter(import_df.columns)

    invalid_columns = list(counter_import.keys() - counter_total.keys())

    if not invalid_columns:
        st.write("待导入法院跟进状态: 数量 ", import_df.shape[0])
        st.dataframe(import_df)
    else:
        st.error(f"待导入法院跟进状态存在非法列名: {', '.join(invalid_columns)}")

    null_flag = False
    # 检查空值并提示
    for column in ["用户名", "listing_id\n（必填）"]:
        null_count = import_df[column].null_count()
        if null_count > 0:
            null_flag = True
            st.error(f'"{column}" 有 {null_count} 个空值')

valid_import = bool(import_excel) and not bool(invalid_columns) and not null_flag

if valid_import:
    st.success("待导入法院跟进状态验证通过")

col_11, col_12, _, _ = st.columns(4)

with col_11:
    year_import = st.selectbox("导入年份", [2025, 2026, 2027])

with col_12:
    month_import = st.selectbox("导入月份", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])

date_import = f"{year_import}-{month_import:02d}"

if st.button(
    "导入法院跟进状态",
    use_container_width=True,
    key="import_button",
    disabled=not valid_import,
):
    try:
        import_df_unique = import_df.join(
            total_df.select(["用户名", "listing_id\n（必填）"]),  # 只提取关键列用于比较
            on=["用户名", "listing_id\n（必填）"],
            how="anti",  # 反连接：只保留 df2 中不匹配的行
        )

        # 为导入的法院跟进状态添加导入时间
        import_df_unique = import_df_unique.with_columns(
            pl.lit(date_import).alias("导入时间")
        )

        # 合并 df1 和去重后的 df2，处理列不完全相同的情况
        total_df = pl.concat([total_df, import_df_unique], how="diagonal")

        total_df.cast(pl.Utf8).write_parquet(total_court_path, compression="snappy")

        st.success(f"成功导入 {import_df_unique.shape[0]} 条法院跟进状态")
        time.sleep(3)
        st.rerun()
    except Exception as e:
        st.error(f"导入失败: {e}")
        logger.error(f"导入失败: {e}")

with st.expander("点击下拉菜单，删除当前批次(导入时间)的所有法院跟进状态", expanded=False):
    st.warning("删除后无法找回，请慎重！")
    confirm_batch = st.text_input(
        "输入要删除的批次ID(导入时间)",
        placeholder="为避免误删，请手动输入当前批次ID(导入时间)，例如'2024-05'",
        label_visibility="collapsed",
        key="confirm_batch_id",
    )
    if st.button("确认删除", type="primary"):
        if confirm_batch == date_selected:
            try:
                total_df = total_df.filter(pl.col("导入时间") != date_selected)
                total_df.cast(pl.Utf8).write_parquet(
                    total_court_path, compression="snappy"
                )
                st.success("删除成功")
                time.sleep(3)
                st.rerun()
            except Exception as e:
                logger.error(e)
                st.error(f"删除失败: {e}")
        else:
            st.error("请选择正确的批次ID")