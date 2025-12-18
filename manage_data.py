import polars as pl


# df = pl.read_parquet("data/案件总表.parquet").cast(pl.Utf8)
# df = df.clear()
# df.cast(pl.Utf8).write_parquet("data/案件总表.parquet", compression="snappy")


# df = pl.read_excel("template/0_案件总表模板.xlsx").cast(pl.Utf8)
# df.cast(pl.Utf8).write_parquet("data/案件总表.parquet", compression="snappy")

df = pl.read_excel("template/3_法院跟进状态表.xlsx").cast(pl.Utf8)
print(df.columns)
# df = df.with_columns(导入时间=pl.lit("2025-08").cast(pl.Utf8))
# df = df.select(["导入时间", *[col for col in df.columns if col != "导入时间"]])
# df = df.clear()
# df.cast(pl.Utf8).write_parquet("data/法院跟进状态表.parquet", compression="snappy")

# df = pl.read_excel("template/4_案件还款计划表.xlsx").cast(pl.Utf8)
# df = df.with_columns(导入时间=pl.lit("2025-08").cast(pl.Utf8))
# df = df.select(["导入时间", *[col for col in df.columns if col != "导入时间"]])
# df = df.clear()
# df.cast(pl.Utf8).write_parquet("data/案件还款计划表.parquet", compression="snappy")
