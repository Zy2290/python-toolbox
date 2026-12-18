"""多功能工具箱 · Streamlit Web 版。

运行方式：
    streamlit run app.py
"""

from __future__ import annotations

import hashlib
import math
import time

import pandas as pd
import plotly.express as px
import streamlit as st

from core.calculator import calculate
from core.data import (
    aggregate_series,
    categorical_columns,
    clean_dataframe,
    date_columns,
    load_demo_dataframe,
    numeric_columns,
    read_table,
    summarize_numeric,
    to_csv_bytes,
)
from core.password import (
    build_pools,
    entropy_label,
    generate_password,
)
from core.text import SAMPLE_TEXT, analyze_text
from core.ui import (
    ACCENT,
    app_footer,
    callout,
    empty_state,
    esc,
    feature_card,
    hero,
    inject_css,
    page_header,
    section_heading,
    sidebar_brand,
    sidebar_note,
    style_figure,
)

st.set_page_config(
    page_title="多功能工具箱 · Python Workbench",
    page_icon="🧰",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get help": None,
        "Report a bug": None,
        "About": "多功能工具箱 Web 版 · 使用 Streamlit、Pandas、Plotly 与 Jieba 构建。",
    },
)

PAGE_HOME = "🏠 工作台首页"
PAGE_DATA = "📊 数据洞察"
PAGE_TEXT = "📝 文本分析"
PAGE_PASSWORD = "🔐 密码生成"
PAGE_CALC = "🧮 表达式计算器"
PAGES = [PAGE_HOME, PAGE_DATA, PAGE_TEXT, PAGE_PASSWORD, PAGE_CALC]

PLOT_CONFIG = {"displayModeBar": False, "responsive": True}


@st.cache_data(show_spinner=False)
def _load_demo() -> pd.DataFrame:
    return load_demo_dataframe()


@st.cache_data(show_spinner=False)
def _load_uploaded(data: bytes, filename: str) -> pd.DataFrame:
    return read_table(data, filename)


def _go_to(page: str) -> None:
    st.session_state.nav = page


def _metric_row(metrics: list[tuple[str, str]]) -> None:
    columns = st.columns(len(metrics))
    for column, (label, value) in zip(columns, metrics):
        column.metric(label, value)


def _index_of(options: list[str], preferred: str) -> int:
    return options.index(preferred) if preferred in options else 0


# ---------------------------------------------------------------------------
# 首页
# ---------------------------------------------------------------------------
def render_home() -> None:
    hero(
        "Python Workbench · Web Edition",
        "把 Python 小工具，装进浏览器。",
        "从桌面版多功能工具箱升级而来的 Streamlit 工作台。"
        "数据洞察、文本分析、随机密码与表达式计算，四个模块在同一个页面里随时可用。",
        ["数据洞察", "中文分词", "密码生成", "安全计算", "无需安装"],
    )

    section_heading(
        "MODULES",
        "四个模块，一个入口",
        "每个模块都由独立的 Python 逻辑模块支撑，界面只负责展示与交互。",
    )

    cards = [
        (
            "01",
            "📊",
            PAGE_DATA,
            "数据洞察",
            "上传 CSV / Excel 表格，或使用内置的 288 条销售数据，完成清洗、筛选、统计与交互式图表分析。",
            ["Pandas", "Plotly", "CSV / Excel"],
        ),
        (
            "02",
            "📝",
            PAGE_TEXT,
            "文本分析",
            "基于 Jieba 的中英文分词与词频统计，支持停用词过滤、最短词长设置和 TF-IDF 关键词提取。",
            ["Jieba", "词频", "TF-IDF"],
        ),
        (
            "03",
            "🔐",
            PAGE_PASSWORD,
            "密码生成",
            "使用 secrets 生成密码学安全的随机密码，自动保证每种已选字符至少出现一次，并估算信息熵强度。",
            ["secrets", "信息熵", "可复制"],
        ),
        (
            "04",
            "🧮",
            PAGE_CALC,
            "表达式计算器",
            "用调度场算法把中缀表达式转成后缀表达式，再用栈求值。支持括号、乘方与一元负号，全程不使用 eval。",
            ["调度场算法", "栈", "不使用 eval"],
        ),
    ]

    columns = st.columns(2, gap="large")
    for index, (number, icon, page, title, description, tags) in enumerate(cards):
        with columns[index % 2]:
            with st.container(border=True):
                feature_card(number, icon, title, description, tags)
                st.button(
                    f"进入 {title} →",
                    key=f"home_card_{index}",
                    on_click=_go_to,
                    args=(page,),
                    type="primary" if index == 0 else "secondary",
                    use_container_width=True,
                )

    section_heading("DESIGN NOTES", "这次升级改了什么", "保留桌面版的核心功能，把交互方式换成 Web。")
    note_columns = st.columns(3)
    with note_columns[0]:
        callout("从窗口到浏览器", "原来的 tkinter 桌面窗口变成 Streamlit 页面，打开链接就能使用，不必再安装 Python 环境。")
    with note_columns[1]:
        callout("从静态图到可交互", "数据图表改为 Plotly，鼠标悬停即可查看具体数值，统计表和筛选结果也会实时变化。")
    with note_columns[2]:
        callout("核心实现继续保留", "密码仍由 secrets 生成，表达式仍用调度场算法与栈计算，并且没有使用 eval。")


# ---------------------------------------------------------------------------
# 数据洞察
# ---------------------------------------------------------------------------
def render_data_page() -> None:
    page_header(
        "DATA INSIGHT",
        "数据洞察",
        "上传 CSV 或 Excel，或直接用内置销售示例数据，完成清洗、筛选、描述统计与交互式可视化。",
    )

    source = st.radio(
        "数据来源",
        ["使用内置示例数据", "上传 CSV / Excel"],
        horizontal=True,
        key="data_source",
        label_visibility="collapsed",
    )

    uploaded = None
    if source == "使用内置示例数据":
        raw_df = _load_demo()
        data_sig = "demo"
        st.caption("内置示例：某门店 2025 年 11 月销售明细，共 288 行、6 个字段。")
    else:
        uploaded = st.file_uploader(
            "上传数据文件",
            type=["csv", "xlsx", "xls"],
            help="支持 UTF-8 / GB18030 编码的 CSV，以及 Excel 文件，最大 30 MB。",
        )
        if uploaded is None:
            empty_state("📤", "等待上传数据", "可以上传 CSV、XLSX 或 XLS 文件；也可以切换回上方，使用内置销售数据。")
            return
        raw_bytes = uploaded.getvalue()
        data_sig = f"{uploaded.name}-{uploaded.size}-{hashlib.md5(raw_bytes).hexdigest()[:8]}"
        try:
            raw_df = _load_uploaded(raw_bytes, uploaded.name)
        except Exception as error:  # 文件格式问题给出友好提示
            st.error(f"无法读取这个文件：{error}")
            return
        st.caption(f"已读取：{uploaded.name}")

    if raw_df.empty:
        st.warning("这个文件里没有可分析的数据行。")
        return

    with st.expander("🧹 清洗与筛选", expanded=True):
        clean_left, clean_right = st.columns(2)
        drop_duplicates = clean_left.toggle(
            "删除重复行",
            value=False,
            key=f"drop_dup_{data_sig}",
            help="对所有字段完全相同的行只保留一条。",
        )
        drop_missing = clean_right.toggle(
            "删除含缺失值的行",
            value=False,
            key=f"drop_missing_{data_sig}",
            help="只要任意字段为空，就删除整行。",
        )
        df = clean_dataframe(raw_df, drop_duplicates, drop_missing)
        removed = len(raw_df) - len(df)

        category_columns = [
            column
            for column in categorical_columns(df)
            if 1 < df[column].nunique(dropna=True) <= 100
        ]
        if category_columns:
            filter_left, filter_right = st.columns([1, 2])
            filter_column = filter_left.selectbox(
                "按文本字段筛选",
                ["不筛选"] + category_columns,
                key=f"filter_col_{data_sig}",
            )
            if filter_column != "不筛选":
                options = sorted(df[filter_column].dropna().astype(str).unique().tolist())
                selected = filter_right.multiselect(
                    f"保留「{filter_column}」中的哪些值",
                    options,
                    default=None,
                    placeholder="默认保留全部",
                    key=f"filter_values_{data_sig}_{filter_column}",
                )
                if selected:
                    df = df[df[filter_column].astype(str).isin(selected)].reset_index(drop=True)
        st.caption(
            f"当前数据 {len(df):,} 行"
            + (f"，清洗共移除 {removed:,} 行。" if removed else "，没有行被清洗移除。")
        )

    if df.empty:
        st.warning("清洗或筛选后没有剩余数据，请放宽条件。")
        return

    numeric = numeric_columns(df)
    date_cols = date_columns(df)
    date_config = {
        column: st.column_config.DateColumn(column, format="YYYY-MM-DD")
        for column in date_cols
    }
    _metric_row(
        [
            ("数据行数", f"{len(df):,}"),
            ("字段数", str(df.shape[1])),
            ("缺失值", f"{int(df.isna().sum().sum()):,}"),
            ("数值字段", str(len(numeric))),
        ]
    )

    if numeric:
        preview_tab, stats_tab = st.tabs(["📋 数据预览", "📐 字段统计"])
        with preview_tab:
            st.dataframe(
                df,
                use_container_width=True,
                height=360,
                hide_index=True,
                column_config=date_config,
            )
            export_df = df.copy()
            for column in date_cols:
                export_df[column] = export_df[column].dt.strftime("%Y-%m-%d")
            st.download_button(
                "⬇️ 下载当前数据（CSV）",
                data=to_csv_bytes(export_df),
                file_name="cleaned_data.csv",
                mime="text/csv",
                key=f"download_data_{data_sig}",
            )
        with stats_tab:
            summary = summarize_numeric(df)
            st.dataframe(
                summary.round(3),
                use_container_width=True,
                height=360,
                column_config={
                    "字段": st.column_config.TextColumn("字段"),
                    "有效值": st.column_config.NumberColumn("有效值", format="%d"),
                    "缺失值": st.column_config.NumberColumn("缺失值", format="%d"),
                },
            )
            st.caption("标准差按样本标准差计算（pandas 默认 ddof=1）。")
    else:
        st.dataframe(
            df,
            use_container_width=True,
            height=360,
            hide_index=True,
            column_config=date_config,
        )

    if not numeric:
        st.info("当前数据里没有数值字段，因此暂时无法绘制图表。")
        return

    st.markdown("")
    section_heading("VISUAL LAB", "图表实验室", "选择图表类型和字段，图表会根据当前的清洗与筛选结果实时更新。")

    chart_type = st.selectbox(
        "图表类型",
        ["柱状图", "折线图", "饼图", "散点图", "直方图"],
        key=f"chart_type_{data_sig}",
    )
    all_columns = list(df.columns)
    dates = date_cols

    with st.container(border=True):
        if chart_type in ("柱状图", "折线图"):
            x_options = all_columns
            y_options = numeric
            default_x = "日期" if chart_type == "折线图" and "日期" in x_options else (
                "城市" if "城市" in x_options else x_options[0]
            )
            default_y = "销售额" if "销售额" in y_options else y_options[0]

            c1, c2, c3 = st.columns([1.2, 1.2, 1])
            x = c1.selectbox(
                "横轴字段",
                x_options,
                index=_index_of(x_options, default_x),
                key=f"chart_x_{chart_type}_{data_sig}",
            )
            y = c2.selectbox(
                "纵轴数值",
                y_options,
                index=_index_of(y_options, default_y),
                key=f"chart_y_{chart_type}_{data_sig}",
            )
            agg_label = c3.selectbox(
                "聚合方式",
                ["求和", "平均值", "中位数", "最大值", "最小值", "计数"],
                key=f"chart_agg_{chart_type}_{data_sig}",
            )
            agg_map = {
                "求和": "sum", "平均值": "mean", "中位数": "median",
                "最大值": "max", "最小值": "min", "计数": "count",
            }
            agg = agg_map[agg_label]

            if chart_type == "柱状图":
                top_n = st.slider(
                    "最多显示类别数", 5, 20, 10, key=f"chart_topn_{data_sig}"
                )
                plot_df = aggregate_series(df, x, y, agg, top_n=top_n)
                colors = ACCENT if x in dates else None
                fig = px.bar(
                    plot_df,
                    x=x,
                    y=y,
                    color=None if colors else x,
                    color_discrete_sequence=[ACCENT],
                    text_auto=True,
                )
                fig.update_layout(showlegend=False)
                fig.update_traces(textposition="outside", cliponaxis=False, marker_line_width=0)
            else:
                plot_df = aggregate_series(df, x, y, agg)
                try:
                    plot_df = plot_df.sort_values(by=x)
                except TypeError:
                    pass
                fig = px.line(
                    plot_df,
                    x=x,
                    y=y,
                    markers=True,
                    color_discrete_sequence=[ACCENT],
                )
                fig.update_traces(
                    line={"width": 3},
                    marker={"size": 7, "line": {"width": 1, "color": "#FFFFFF"}},
                    fill="tozeroy",
                    fillcolor="rgba(15, 118, 110, 0.07)",
                )

            fig.update_layout(
                xaxis_title=x,
                yaxis_title=f"{y}（{agg_label}）",
            )
            style_figure(fig, 420)
            st.plotly_chart(fig, use_container_width=True, theme=None, config=PLOT_CONFIG)
            st.caption(f"共使用 {len(df):,} 行数据，按「{x}」聚合「{y}」，聚合方式：{agg_label}。")

        elif chart_type == "饼图":
            x_candidates = categorical_columns(df) + dates
            if not x_candidates:
                st.info("饼图需要至少一个文本字段或日期字段。")
                return
            default_x = "产品" if "产品" in x_candidates else x_candidates[0]
            default_y = "销售额" if "销售额" in numeric else numeric[0]
            c1, c2 = st.columns(2)
            x = c1.selectbox(
                "分类字段",
                x_candidates,
                index=_index_of(x_candidates, default_x),
                key=f"chart_pie_x_{data_sig}",
            )
            y = c2.selectbox(
                "数值字段",
                numeric,
                index=_index_of(numeric, default_y),
                key=f"chart_pie_y_{data_sig}",
            )
            top_n = st.slider("最多显示分类数", 4, 12, 8, key=f"chart_pie_topn_{data_sig}")
            plot_df = aggregate_series(df, x, y, "sum", top_n=top_n)
            fig = px.pie(
                plot_df,
                names=x,
                values=y,
                hole=0.52,
                color_discrete_sequence=[
                    "#0F766E", "#F59E0B", "#2563EB", "#7C3AED",
                    "#DB2777", "#0891B2", "#EA580C", "#64748B",
                    "#14B8A6", "#A855F7", "#84CC16", "#F43F5E",
                ],
            )
            fig.update_traces(
                textposition="inside",
                textinfo="percent+label",
                marker={"line": {"color": "#FFFFFF", "width": 2}},
            )
            style_figure(fig, 430)
            st.plotly_chart(fig, use_container_width=True, theme=None, config=PLOT_CONFIG)
            st.caption(f"按「{x}」汇总「{y}」，仅显示数值最高的 {min(top_n, len(plot_df))} 个分类。")

        elif chart_type == "散点图":
            if len(numeric) < 2:
                st.info("散点图至少需要两个数值字段。")
                return
            color_candidates = ["不区分"] + categorical_columns(df)
            c1, c2, c3 = st.columns(3)
            x = c1.selectbox(
                "横轴数值",
                numeric,
                index=_index_of(numeric, numeric[0]),
                key=f"chart_scatter_x_{data_sig}",
            )
            y = c2.selectbox(
                "纵轴数值",
                numeric,
                index=_index_of(numeric, numeric[1] if numeric[0] == x else numeric[0]),
                key=f"chart_scatter_y_{data_sig}",
            )
            color_choice = c3.selectbox(
                "颜色分组",
                color_candidates,
                key=f"chart_scatter_color_{data_sig}",
            )
            scatter_df = df.dropna(subset=[x, y])
            fig = px.scatter(
                scatter_df,
                x=x,
                y=y,
                color=None if color_choice == "不区分" else color_choice,
                color_discrete_sequence=[
                    "#0F766E", "#F59E0B", "#2563EB", "#7C3AED",
                    "#DB2777", "#0891B2", "#EA580C", "#64748B",
                ],
                opacity=0.78,
            )
            fig.update_traces(marker={"size": 8, "line": {"width": 1, "color": "#FFFFFF"}})
            fig.update_layout(xaxis_title=x, yaxis_title=y)
            style_figure(fig, 440)
            st.plotly_chart(fig, use_container_width=True, theme=None, config=PLOT_CONFIG)
            st.caption("每个点代表一行数据；若颜色分组字段太多，可以改用柱状图观察汇总。")

        else:
            c1, c2 = st.columns([1.4, 1])
            x = c1.selectbox(
                "数值字段",
                numeric,
                index=_index_of(numeric, "销售额" if "销售额" in numeric else numeric[0]),
                key=f"chart_hist_x_{data_sig}",
            )
            bins = c2.slider("分箱数量", 5, 50, 20, key=f"chart_hist_bins_{data_sig}")
            hist_df = df.dropna(subset=[x])
            fig = px.histogram(
                hist_df,
                x=x,
                nbins=bins,
                color_discrete_sequence=[ACCENT],
                opacity=0.88,
            )
            fig.update_traces(
                marker={"line": {"color": "#FFFFFF", "width": 1}},
                hovertemplate="区间：%{x}<br>频数：%{y}<extra></extra>",
            )
            fig.update_layout(
                xaxis_title=x,
                yaxis_title="频数",
                bargap=0.06,
            )
            style_figure(fig, 420)
            st.plotly_chart(fig, use_container_width=True, theme=None, config=PLOT_CONFIG)
            st.caption(f"对「{x}」的 {len(hist_df):,} 个有效数值做 {bins} 个分箱的频数直方图。")


# ---------------------------------------------------------------------------
# 文本分析
# ---------------------------------------------------------------------------
def _set_text(value: str) -> None:
    st.session_state.text_input = value


def render_text_page() -> None:
    page_header(
        "TEXT ANALYTICS",
        "文本分析",
        "输入或粘贴一段中英文文本，使用 Jieba 分词统计词频、过滤停用词，并提取 TF-IDF 关键词。",
    )

    input_col, overview_col = st.columns([1.35, 1], gap="large")
    with input_col:
        section_heading("INPUT", "输入文本", "按 Ctrl+Enter 或点击空白处即可刷新分析结果。")
        st.text_area(
            "待分析文本",
            key="text_input",
            height=310,
            placeholder="在这里粘贴一段中文或英文文本……",
            label_visibility="collapsed",
        )
        button_left, button_right = st.columns(2)
        button_left.button(
            "✨ 载入示例文本",
            on_click=_set_text,
            args=(SAMPLE_TEXT,),
            use_container_width=True,
        )
        button_right.button(
            "清空文本",
            on_click=_set_text,
            args=("",),
            use_container_width=True,
        )
        option_left, option_right = st.columns(2)
        top_n = option_left.slider("展示高频词数量", 5, 30, 15, key="text_top_n")
        min_len = option_right.selectbox(
            "最短词长",
            [2, 3, 4],
            index=0,
            format_func=lambda value: f"{value} 个字符",
            key="text_min_len",
        )
        drop_stopwords = st.toggle("过滤常见停用词", value=True, key="text_stopwords")

    text = st.session_state.get("text_input", "")
    result = None

    with overview_col:
        section_heading("OVERVIEW", "文本概览")
        if not text.strip():
            empty_state(
                "📝",
                "从一段文字开始",
                "在左侧输入文本，或点击「载入示例文本」。分析会自动刷新，无需提交。",
            )
        else:
            result = analyze_text(
                text,
                top_n=top_n,
                min_len=min_len,
                drop_stopwords=drop_stopwords,
            )
            stats = result.stats
            first_row, second_row = st.columns(2)
            first_row.metric("总字符数", f"{stats['总字符数']:,}")
            second_row.metric("有效词条", f"{stats['有效词条数']:,}")
            first_row.metric("不同词条", f"{stats['不同词条数']:,}")
            second_row.metric("句子数", f"{stats['句子数']:,}")
            st.caption(
                f"中文 {stats['中文字符数']:,} 字 · 英文 {stats['英文单词数']:,} 词 · "
                f"{stats['行数']:,} 行"
            )
            if result.total_tokens == 0:
                st.warning("没有找到符合条件的中英文词语。可以试试关闭停用词过滤，或把最短词长改为 2。")

    if result is None:
        return

    st.markdown("")
    chart_col, keyword_col = st.columns([1.55, 1], gap="large")
    with chart_col:
        with st.container(border=True):
            section_heading(
                "FREQUENCY",
                "高频词排行",
                "横向条形图按出现次数从高到低排列。",
            )
            if result.frequencies.empty:
                empty_state("📊", "暂无可视化词条", "当前文本没有符合筛选条件的词语。")
            else:
                plot_df = result.frequencies.head(min(top_n, 15)).sort_values("次数")
                fig = px.bar(
                    plot_df,
                    x="次数",
                    y="词语",
                    orientation="h",
                    color="次数",
                    color_continuous_scale=["#CCFBF1", "#5EEAD4", "#0F766E"],
                    text="次数",
                )
                fig.update_layout(
                    coloraxis_showscale=False,
                    xaxis_title="出现次数",
                    yaxis_title="",
                    height=470,
                    margin={"l": 12, "r": 28, "t": 20, "b": 16},
                )
                fig.update_traces(textposition="outside", cliponaxis=False)
                fig.update_xaxes(showgrid=True, gridcolor="#EDF2F7")
                fig.update_yaxes(showgrid=False)
                style_figure(fig, 470)
                st.plotly_chart(fig, use_container_width=True, theme=None, config=PLOT_CONFIG)

    with keyword_col:
        with st.container(border=True):
            section_heading(
                "KEYWORDS",
                "关键词提取",
                "Jieba 的 TF-IDF 算法按词语的重要程度排序。",
            )
            if result.keywords.empty:
                empty_state("🔑", "暂无关键词", "文本太短时，TF-IDF 可能无法提取出有意义的关键词。")
            else:
                keyword_tags = "".join(
                    f'<span class="tag-pill">{esc(word)}</span>'
                    for word in result.keywords["关键词"].tolist()
                )
                st.markdown(f'<div class="tag-cloud">{keyword_tags}</div>', unsafe_allow_html=True)
                max_weight = float(result.keywords["权重"].max()) or 1.0
                keyword_rows = "".join(
                    "<div class=\"keyword-row\">"
                    f"<span class=\"keyword-rank\">{index:02d}</span>"
                    f"<span class=\"keyword-word\">{esc(row['关键词'])}</span>"
                    f"<span class=\"keyword-bar\"><span style=\"width:{row['权重'] / max_weight * 100:.1f}%\"></span></span>"
                    f"<span class=\"keyword-weight\">{row['权重']:.4f}</span>"
                    "</div>"
                    for index, (_, row) in enumerate(result.keywords.iterrows(), start=1)
                )
                st.markdown(f'<div class="keyword-list">{keyword_rows}</div>', unsafe_allow_html=True)

    section_heading("TOKENS", "词频明细", f"展示出现次数最多的 {min(top_n, len(result.frequencies))} 个词条。")
    if not result.frequencies.empty:
        display = result.frequencies.copy()
        display["占比"] = (display["占比"] * 100).round(2)
        display = display.rename(columns={"占比": "占比（%）"})
        st.dataframe(display, use_container_width=True, hide_index=True, height=320)
        st.download_button(
            "⬇️ 下载词频表（CSV）",
            data=to_csv_bytes(result.frequencies),
            file_name="word_frequency.csv",
            mime="text/csv",
            key="download_words",
        )


# ---------------------------------------------------------------------------
# 密码生成
# ---------------------------------------------------------------------------
def _password_meta(length: int, pool_size: int, label: str) -> dict:
    bits = length * math.log2(pool_size) if pool_size > 1 else 0.0
    text, color, percent = entropy_label(bits)
    return {
        "length": length,
        "pool": pool_size,
        "bits": bits,
        "strength": text,
        "color": color,
        "percent": percent,
        "time": time.strftime("%H:%M:%S"),
        "label": label,
    }


def render_password_page() -> None:
    page_header(
        "PASSWORD STUDIO",
        "密码生成",
        "使用 Python 标准库 secrets 生成密码学安全随机密码，可自定义长度、字符集，并实时查看信息熵强度。",
    )

    if "pw_current" not in st.session_state:
        default_pools = build_pools()
        st.session_state.pw_current = generate_password()
        st.session_state.pw_meta = _password_meta(
            16, len("".join(default_pools)), "默认设置"
        )
    if "pw_history" not in st.session_state:
        st.session_state.pw_history = []

    config_col, result_col = st.columns([1, 1.12], gap="large")
    with config_col:
        with st.container(border=True):
            section_heading("CONFIG", "生成设置", "长度越长、字符集越大，暴力破解所需的尝试次数越多。")
            length = st.slider("密码长度", 8, 64, 16, key="pw_length")
            lower_col, upper_col = st.columns(2)
            use_lower = lower_col.checkbox("小写字母 a-z", value=True, key="pw_lower")
            use_upper = upper_col.checkbox("大写字母 A-Z", value=True, key="pw_upper")
            digit_col, symbol_col = st.columns(2)
            use_digits = digit_col.checkbox("数字 0-9", value=True, key="pw_digits")
            use_symbols = symbol_col.checkbox("特殊符号", value=True, key="pw_symbols")
            exclude_ambiguous = st.checkbox(
                "排除易混淆字符（0/O、1/l/I 等）",
                value=False,
                key="pw_exclude",
            )
            pools = build_pools(
                use_lower, use_upper, use_digits, use_symbols, exclude_ambiguous
            )
            required = len(pools)
            invalid = required == 0 or length < required
            if required == 0:
                st.warning("至少需要选择一种字符类型。")
            elif length < required:
                st.warning(f"当前选了 {required} 种字符类型，密码长度至少需要 {required} 位。")

            if st.button(
                "🔐 生成新密码",
                type="primary",
                use_container_width=True,
                disabled=invalid,
                key="pw_generate",
            ):
                password = generate_password(
                    length,
                    use_lower,
                    use_upper,
                    use_digits,
                    use_symbols,
                    exclude_ambiguous,
                )
                pool_size = len("".join(pools))
                meta = _password_meta(length, pool_size, "自定义设置")
                st.session_state.pw_current = password
                st.session_state.pw_meta = meta
                st.session_state.pw_history.insert(
                    0, {"password": password, "meta": meta}
                )
                st.session_state.pw_history = st.session_state.pw_history[:6]

    meta = st.session_state.pw_meta
    with result_col:
        with st.container(border=True):
            section_heading("RESULT", "本次生成")
            st.code(st.session_state.pw_current, language=None)
            st.markdown(
                f"""
                <div class="pw-panel">
                    <div class="pw-label">
                        <span>密码强度</span>
                        <strong style="color:{meta['color']}">{esc(meta['strength'])}</strong>
                    </div>
                    <div class="pw-meter"><div style="width:{meta['percent']}%;background:{meta['color']};"></div></div>
                    <div class="pw-meta">
                        <span>长度 {meta['length']} 位</span>
                        <span>字符集 {meta['pool']} 个</span>
                        <span>信息熵 {meta['bits']:.1f} bit</span>
                        <span>{esc(meta['label'])}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.caption("点击代码块右上角的复制按钮即可复制。密码只保存在当前浏览器会话中。")
        st.markdown("")
        callout(
            "为什么用 secrets，而不是 random？",
            "random 生成的是可预测的伪随机数，适合抽签和游戏；secrets 使用操作系统提供的安全随机源，专为密码、令牌和安全密钥设计。",
        )

    if st.session_state.pw_history:
        with st.expander(f"最近生成记录（{len(st.session_state.pw_history)} 条）"):
            for item in st.session_state.pw_history:
                history_col, time_col = st.columns([5, 1])
                history_col.code(item["password"], language=None)
                time_col.caption(f"{item['meta']['time']}\n\n{item['meta']['strength']}")


# ---------------------------------------------------------------------------
# 表达式计算器
# ---------------------------------------------------------------------------
def _calc_append(character: str) -> None:
    st.session_state.calc_expr = st.session_state.get("calc_expr", "") + character


def _calc_key(label: str) -> None:
    mapping = {"×": "*", "÷": "/", "−": "-", "＋": "+"}
    if label == "C":
        st.session_state.calc_expr = ""
    elif label == "⌫":
        st.session_state.calc_expr = st.session_state.get("calc_expr", "")[:-1]
    else:
        _calc_append(mapping.get(label, label))


def _calc_submit() -> None:
    expression = st.session_state.get("calc_expr", "").strip()
    result, error, postfix = calculate(expression)
    st.session_state.calc_result = {
        "expr": expression,
        "result": result,
        "error": error,
        "postfix": postfix,
    }


def _calc_example(expression: str) -> None:
    st.session_state.calc_expr = expression
    _calc_submit()


def render_calculator_page() -> None:
    page_header(
        "EXPRESSION ENGINE",
        "表达式计算器",
        "使用调度场算法和栈计算数学表达式：先中缀转后缀，再扫描后缀表达式求值。整个流程不使用 eval。",
    )

    if "calc_expr" not in st.session_state:
        st.session_state.calc_expr = "3 * (4 + 2) - 5"
    if "calc_result" not in st.session_state:
        _calc_submit()

    calc_col, info_col = st.columns([1.32, 1], gap="large")
    with calc_col:
        with st.container(border=True):
            section_heading("INPUT", "输入表达式", "可以直接用键盘输入，也可以用下方按键点选。按 Enter 立即计算。")
            st.text_input(
                "表达式",
                key="calc_expr",
                placeholder="例如：3 * (4 + 2) - 5",
                on_change=_calc_submit,
                label_visibility="collapsed",
            )
            st.button(
                "＝ 计算结果",
                type="primary",
                use_container_width=True,
                on_click=_calc_submit,
                key="calc_submit_button",
            )

            current = st.session_state.get("calc_expr", "").strip()
            saved = st.session_state.get("calc_result")
            if saved and saved.get("expr") == current and current:
                if saved.get("error"):
                    st.error(f"无法计算：{saved['error']}")
                else:
                    st.markdown(
                        f"""
                        <div class="calc-result">
                            <div class="label">计算结果</div>
                            <div class="value">{esc(saved['result'])}</div>
                            <div class="expression">原式：{esc(current)}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    with st.expander("查看解析结果：后缀表达式"):
                        st.code(" ".join(saved["postfix"] or []), language=None)
                        st.caption("求值时从左到右扫描，数字入栈；遇到运算符就弹出两个数计算，再把结果压回栈。")
            elif current:
                st.caption("表达式已修改。点击「＝ 计算结果」或按 Enter 更新结果。")

            st.markdown("##### 快捷按键")
            keypad = [
                ["C", "⌫", "(", ")"],
                ["7", "8", "9", "÷"],
                ["4", "5", "6", "×"],
                ["1", "2", "3", "−"],
                ["0", ".", "^", "＋"],
            ]
            for row in keypad:
                columns = st.columns(4)
                for column, label in zip(columns, row):
                    column.button(
                        label,
                        key=f"calc_key_{label}",
                        use_container_width=True,
                        on_click=_calc_key,
                        args=(label,),
                    )

    with info_col:
        with st.container(border=True):
            section_heading("RULES", "运算符与规则", "支持四则运算、取余、乘方与括号。")
            st.markdown(
                """
                | 写法 | 含义 | 示例 |
                | --- | --- | --- |
                | `+` `-` | 加、减 | `12 + 8` |
                | `*` `/` | 乘、除 | `15 / 4` |
                | `%` | 取余 | `17 % 5` |
                | `^` | 乘方 | `2 ^ 10` |
                | `()` | 改变优先级 | `(2 + 3) * 4` |

                优先级从高到低：括号 → 乘方 / 一元负号 → 乘除取余 → 加减。
                """
            )
            st.markdown("##### 试一试")
            examples = [
                "3 * (4 + 2) - 5",
                "2 ^ 10",
                "-2 ^ 2",
                "2 ^ -2",
                "(15 + 5) / 4",
                "17 % 5",
            ]
            example_columns = st.columns(2)
            for index, expression in enumerate(examples):
                example_columns[index % 2].button(
                    expression,
                    key=f"calc_example_{index}",
                    use_container_width=True,
                    on_click=_calc_example,
                    args=(expression,),
                )
        st.markdown("")
        callout(
            "没有使用 eval",
            "eval 会执行字符串里的任意 Python 代码。这里先做词法分析，再用调度场算法转成后缀表达式，最后用栈求值，既安全也能展示经典的栈应用。",
        )


def main() -> None:
    inject_css()
    if "nav" not in st.session_state:
        st.session_state.nav = PAGE_HOME

    with st.sidebar:
        sidebar_brand()
        page = st.radio(
            "功能导航",
            PAGES,
            key="nav",
            label_visibility="collapsed",
        )
        sidebar_note()

    if page == PAGE_HOME:
        render_home()
    elif page == PAGE_DATA:
        render_data_page()
    elif page == PAGE_TEXT:
        render_text_page()
    elif page == PAGE_PASSWORD:
        render_password_page()
    else:
        render_calculator_page()

    app_footer()


if __name__ == "__main__":
    main()
