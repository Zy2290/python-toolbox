"""数据读取、清洗与字段识别。"""

from __future__ import annotations

from io import BytesIO, StringIO
from pathlib import Path

import pandas as pd

DEMO_FILE = Path(__file__).resolve().parent.parent / "data" / "sales.csv"
DATE_HINTS = ("日期", "时间", "date", "time", "day", "month", "year")


def prepare_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """清理列名，并尝试把明显的日期列转换成日期类型。"""
    result = df.copy()
    result.columns = [str(column).strip() or f"列{i + 1}" for i, column in enumerate(result.columns)]
    result = result.dropna(axis=0, how="all").reset_index(drop=True)

    for column in result.columns:
        if pd.api.types.is_datetime64_any_dtype(result[column]):
            continue
        lower = str(column).lower()
        if any(hint in lower for hint in DATE_HINTS):
            converted = pd.to_datetime(result[column], errors="coerce")
            non_empty = result[column].notna().sum()
            if non_empty and converted.notna().sum() / non_empty >= 0.8:
                result[column] = converted
    return result


def read_table(data: bytes, filename: str) -> pd.DataFrame:
    """从上传文件的字节中读取 CSV 或 Excel 表格。"""
    suffix = Path(filename).suffix.lower()
    if not data:
        raise ValueError("文件内容为空")

    if suffix == ".csv":
        last_error: Exception | None = None
        for encoding in ("utf-8-sig", "gb18030", "utf-8"):
            try:
                frame = pd.read_csv(StringIO(data.decode(encoding)))
                break
            except (UnicodeDecodeError, pd.errors.ParserError) as error:
                last_error = error
        else:
            raise ValueError(f"CSV 解析失败：{last_error}")
        return prepare_dataframe(frame)

    if suffix in {".xlsx", ".xls"}:
        frame = pd.read_excel(BytesIO(data))
        return prepare_dataframe(frame)

    raise ValueError("仅支持 .csv、.xlsx 和 .xls 文件")


def load_demo_dataframe() -> pd.DataFrame:
    """读取随项目提供的 288 条销售示例数据。"""
    frame = pd.read_csv(DEMO_FILE, encoding="utf-8-sig")
    return prepare_dataframe(frame)


def numeric_columns(df: pd.DataFrame) -> list[str]:
    """排除布尔字段后的数值列。"""
    return [
        column
        for column in df.columns
        if pd.api.types.is_numeric_dtype(df[column]) and not pd.api.types.is_bool_dtype(df[column])
    ]


def categorical_columns(df: pd.DataFrame) -> list[str]:
    """适合做筛选的文本类字段。"""
    return [
        column
        for column in df.columns
        if not pd.api.types.is_numeric_dtype(df[column])
        and not pd.api.types.is_datetime64_any_dtype(df[column])
    ]


def date_columns(df: pd.DataFrame) -> list[str]:
    return [column for column in df.columns if pd.api.types.is_datetime64_any_dtype(df[column])]


def summarize_numeric(df: pd.DataFrame) -> pd.DataFrame:
    """生成数值字段统计表。"""
    columns = numeric_columns(df)
    if not columns:
        return pd.DataFrame()
    summary = df[columns].agg(["count", "mean", "median", "std", "min", "max"]).T
    summary.columns = ["有效值", "平均值", "中位数", "标准差", "最小值", "最大值"]
    summary.insert(0, "缺失值", df[columns].isna().sum().values)
    summary.index.name = "字段"
    return summary


def clean_dataframe(
    df: pd.DataFrame, drop_duplicates: bool = True, drop_missing: bool = False
) -> pd.DataFrame:
    result = df.copy()
    if drop_duplicates:
        result = result.drop_duplicates()
    if drop_missing:
        result = result.dropna()
    return result.reset_index(drop=True)


def aggregate_series(
    df: pd.DataFrame, x: str, y: str, agg: str, top_n: int | None = None
) -> pd.DataFrame:
    """按 x 对 y 做聚合，返回 x/y 两列。"""
    if x not in df.columns or y not in df.columns:
        raise ValueError("所选字段不存在")
    frame = df[[x, y]].dropna()
    if frame.empty:
        raise ValueError("筛选后的数据为空，无法绘制图表")
    result = frame.groupby(x, as_index=False)[y].agg(agg)
    if top_n is not None:
        result = result.sort_values(y, ascending=False).head(top_n)
    return result


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8-sig")
