from io import BytesIO

import pandas as pd
import pytest

from core.calculator import calculate
from core.data import (
    aggregate_series,
    categorical_columns,
    clean_dataframe,
    load_demo_dataframe,
    numeric_columns,
    read_table,
    summarize_numeric,
)
from core.password import (
    build_pools,
    entropy_label,
    generate_password,
    password_entropy,
)
from core.text import SAMPLE_TEXT, analyze_text, extract_tokens


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("3*(4+2)-5", "13"),
        ("2^3^2", "512"),
        ("-2^2", "-4"),
        ("(-2)^2", "4"),
        ("2^-2", "0.25"),
        ("2 ^ -2 ^ 2", "0.0625"),
        ("17 % 5", "2"),
        ("10 ÷ 4", "2.5"),
        ("（3＋4）×2", "14"),
        ("0.1 + 0.2", "0.3"),
    ],
)
def test_calculator_values(expression, expected):
    result, error, postfix = calculate(expression)
    assert error is None
    assert result == expected
    assert postfix


@pytest.mark.parametrize(
    ("expression", "message"),
    [
        ("1/0", "除数不能为 0"),
        ("2^513", "指数绝对值不能超过 512"),
        ("(1+2", "括号不匹配"),
        ("1+2)", "括号不匹配"),
        ("2+", "表达式不完整"),
        ("abc", "无法识别的字符"),
        ("", "表达式为空"),
        ("(-1)^0.5", "负数不能开偶次方"),
    ],
)
def test_calculator_errors(expression, message):
    result, error, postfix = calculate(expression)
    assert result is None
    assert postfix is None
    assert message in error


def test_password_respects_options():
    password = generate_password(
        24,
        use_lower=True,
        use_upper=True,
        use_digits=True,
        use_symbols=True,
        exclude_ambiguous=True,
    )
    assert len(password) == 24
    assert any(char.islower() for char in password)
    assert any(char.isupper() for char in password)
    assert any(char.isdigit() for char in password)
    assert any(char in "!@#$%^&*()-_=+[]{}:,.?/;" for char in password)
    assert not (set(password) & set("0Oo1lI|`'\""))


def test_password_validation_and_entropy():
    with pytest.raises(ValueError):
        generate_password(8, False, False, False, False)
    with pytest.raises(ValueError):
        generate_password(3, True, True, True, True)
    with pytest.raises(ValueError):
        generate_password(1, True, True, False, False)
    assert password_entropy("abcdefgh", 26) == pytest.approx(8 * 4.700439718, rel=1e-6)
    assert entropy_label(30)[0] == "较弱"
    assert entropy_label(120)[0] == "极强"
    assert len(build_pools()) == 4


def test_demo_dataframe_and_summary():
    frame = load_demo_dataframe()
    assert frame.shape == (288, 6)
    assert {"日期", "城市", "产品", "单价", "数量", "销售额"} <= set(frame.columns)
    assert pd.api.types.is_datetime64_any_dtype(frame["日期"])
    assert "销售额" in numeric_columns(frame)
    assert "城市" in categorical_columns(frame)
    summary = summarize_numeric(frame)
    assert "销售额" in summary.index
    assert summary.loc["销售额", "有效值"] == 288
    grouped = aggregate_series(frame, "城市", "销售额", "sum", top_n=3)
    assert list(grouped.columns) == ["城市", "销售额"]
    assert len(grouped) == 3
    assert grouped["销售额"].is_monotonic_decreasing


def test_read_csv_encodings_and_excel():
    csv_frame = pd.DataFrame({"城市": ["北京", "上海"], "销量": [10, 20]})
    assert csv_frame.shape == (2, 2)

    gb_bytes = "城市,销量\n北京,10\n上海,20\n".encode("gb18030")
    parsed = read_table(gb_bytes, "sales.csv")
    assert parsed.loc[0, "城市"] == "北京"
    assert numeric_columns(parsed) == ["销量"]

    buffer = BytesIO()
    csv_frame.to_excel(buffer, index=False, engine="openpyxl")
    excel_frame = read_table(buffer.getvalue(), "sales.xlsx")
    assert excel_frame.shape == (2, 2)

    with pytest.raises(ValueError):
        read_table(b"hello", "notes.txt")


def test_cleaning_deduplicates_and_drops_missing():
    frame = pd.DataFrame({"a": [1, 1, 2, None], "b": ["x", "x", "y", "z"]})
    assert len(clean_dataframe(frame, True, False)) == 3
    cleaned = clean_dataframe(frame, True, True)
    assert len(cleaned) == 2
    assert cleaned["a"].tolist() == [1, 2]


def test_text_analysis_sample():
    result = analyze_text(SAMPLE_TEXT, top_n=15, min_len=2, drop_stopwords=True)
    assert result.stats["总字符数"] == len(SAMPLE_TEXT)
    assert result.total_tokens > 20
    assert not result.frequencies.empty
    assert not result.keywords.empty
    assert set(result.frequencies.columns) == {"词语", "类型", "次数", "占比"}
    assert "的" not in result.frequencies["词语"].tolist()
    assert result.frequencies["次数"].is_monotonic_decreasing
    assert len(result.frequencies) <= 15
    assert 0 <= result.frequencies["占比"].max() <= 1


def test_text_empty_and_token_rules():
    empty = analyze_text("", top_n=10, min_len=2)
    assert empty.total_tokens == 0
    assert empty.frequencies.empty
    assert empty.keywords.empty

    tokens = extract_tokens("Python 数据 分析 的", min_len=2, drop_stopwords=True)
    assert "数据" in tokens
    assert "分析" in tokens
    assert "的" not in tokens
