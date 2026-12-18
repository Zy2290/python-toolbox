"""界面样式、HTML 组件与 Plotly 统一主题。"""

from __future__ import annotations

import html

import streamlit as st

ACCENT = "#0F766E"
PLOT_COLORS = [
    "#0F766E", "#F59E0B", "#2563EB", "#7C3AED",
    "#DB2777", "#0891B2", "#EA580C", "#64748B",
]

CSS = """
<style>
:root {
    --ink: #0B1F33;
    --muted: #64748B;
    --accent: #0F766E;
    --accent-2: #0E7490;
    --line: #E2EAF3;
    --card: rgba(255,255,255,0.94);
}

html, body, [class*="css"] {
    font-family: "Inter", "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif;
}

.stApp {
    background:
        radial-gradient(1100px 520px at 92% -8%, rgba(45, 212, 191, 0.13), transparent 65%),
        radial-gradient(900px 480px at -6% 18%, rgba(59, 130, 246, 0.08), transparent 60%),
        #F5F8FC;
    color: var(--ink);
}

.block-container {
    max-width: 1240px;
    padding-top: 2.4rem;
    padding-bottom: 3.2rem;
}

header[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stToolbar"] {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

/* 隐藏 Streamlit 自带的 "Deploy" 提示，不影响功能 */
[data-testid="stDecoration"] {
    display: none;
}

/* ---------- 侧边栏 ---------- */
[data-testid="stSidebar"] {
    background:
        radial-gradient(520px 300px at 0% 0%, rgba(45, 212, 191, 0.18), transparent 70%),
        linear-gradient(180deg, #071827 0%, #0B2740 58%, #0D3048 100%);
    border-right: 1px solid rgba(255, 255, 255, 0.06);
}

[data-testid="stSidebar"] * {
    color: #E5EEF8;
}

[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding-top: 1.4rem;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #E5EEF8;
}

.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 4px 6px 18px;
}

.brand-mark {
    width: 44px;
    height: 44px;
    border-radius: 13px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 0.95rem;
    letter-spacing: -0.04em;
    color: #052E2B !important;
    background: linear-gradient(135deg, #5EEAD4, #38BDF8);
    box-shadow: 0 8px 22px rgba(45, 212, 191, 0.24);
}

.brand-copy {
    line-height: 1.2;
}

.brand-copy strong {
    display: block;
    color: #FFFFFF;
    font-size: 1.02rem;
    letter-spacing: 0.01em;
}

.brand-copy span {
    display: block;
    margin-top: 5px;
    color: #94A3B8;
    font-size: 0.67rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
}

.sidebar-rule {
    height: 1px;
    margin: 4px 6px 16px;
    background: linear-gradient(90deg, rgba(255,255,255,0.14), transparent);
}

[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 0.35rem;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label {
    display: flex;
    align-items: center;
    width: 100%;
    margin: 0;
    padding: 0.68rem 0.82rem;
    border-radius: 12px;
    border: 1px solid transparent;
    transition: background 0.16s ease, border-color 0.16s ease;
    cursor: pointer;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background: rgba(255, 255, 255, 0.055);
}

[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
    background: linear-gradient(90deg, rgba(45, 212, 191, 0.18), rgba(56, 189, 248, 0.06));
    border-color: rgba(94, 234, 212, 0.28);
    box-shadow: inset 3px 0 0 #2DD4BF;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
    display: none;
}

[data-testid="stSidebar"] div[role="radiogroup"] label p {
    color: #DDE9F5;
    font-size: 0.95rem;
    font-weight: 500;
    margin: 0;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p {
    color: #FFFFFF;
    font-weight: 650;
}

.sidebar-note {
    margin: 20px 4px 8px;
    padding: 14px 15px;
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.045);
}

.sidebar-note b {
    display: block;
    margin-bottom: 6px;
    color: #CCFBF1 !important;
    font-size: 0.8rem;
    font-weight: 650;
}

.sidebar-note span {
    color: #94A3B8 !important;
    font-size: 0.76rem;
    line-height: 1.65;
}

.sidebar-foot {
    margin: 18px 4px 0;
    color: #64748B !important;
    font-size: 0.69rem;
    letter-spacing: 0.03em;
    line-height: 1.7;
}

/* ---------- 首页 Hero ---------- */
.hero {
    position: relative;
    overflow: hidden;
    padding: 44px 44px 40px;
    border-radius: 26px;
    background:
        radial-gradient(640px 340px at 88% 12%, rgba(45, 212, 191, 0.34), transparent 66%),
        radial-gradient(520px 320px at 75% 110%, rgba(59, 130, 246, 0.32), transparent 64%),
        linear-gradient(125deg, #071827 0%, #0C304B 48%, #0F5F5A 100%);
    color: #FFFFFF;
    box-shadow: 0 24px 60px rgba(8, 29, 47, 0.2);
    border: 1px solid rgba(148, 163, 184, 0.16);
}

.hero::after {
    content: "";
    position: absolute;
    inset: 0;
    background-image: linear-gradient(rgba(255,255,255,0.035) 1px, transparent 1px),
                      linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px);
    background-size: 44px 44px;
    mask-image: linear-gradient(to bottom, rgba(0,0,0,0.35), transparent 80%);
    pointer-events: none;
}

.hero > * {
    position: relative;
    z-index: 1;
}

.hero-kicker {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.17em;
    text-transform: uppercase;
    color: #99F6E4;
}

.hero-kicker::before {
    content: "";
    width: 22px;
    height: 1px;
    background: #5EEAD4;
}

.hero h1 {
    margin: 16px 0 12px;
    color: #FFFFFF;
    font-size: clamp(2.3rem, 5vw, 3.65rem);
    line-height: 1.06;
    font-weight: 800;
    letter-spacing: -0.045em;
}

.hero p {
    max-width: 690px;
    margin: 0;
    color: #C7D9EA;
    font-size: 1.02rem;
    line-height: 1.8;
}

.hero-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 9px;
    margin-top: 24px;
}

.chip {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 7px 12px;
    border-radius: 999px;
    border: 1px solid rgba(148, 163, 184, 0.24);
    background: rgba(255, 255, 255, 0.065);
    color: #E2F3F2;
    font-size: 0.78rem;
    line-height: 1;
    backdrop-filter: blur(4px);
}

.chip-dot {
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: #5EEAD4;
    box-shadow: 0 0 0 3px rgba(94, 234, 212, 0.14);
}

/* ---------- 内页标题 ---------- */
.page-head {
    position: relative;
    overflow: hidden;
    margin-bottom: 22px;
    padding: 30px 34px;
    border-radius: 22px;
    background:
        radial-gradient(400px 250px at 92% 0%, rgba(45, 212, 191, 0.26), transparent 65%),
        linear-gradient(120deg, #0A2033 0%, #0E3852 100%);
    box-shadow: 0 18px 40px rgba(8, 29, 47, 0.13);
}

.page-head::after {
    content: "";
    position: absolute;
    right: -36px;
    bottom: -86px;
    width: 230px;
    height: 230px;
    border: 1px solid rgba(94, 234, 212, 0.18);
    border-radius: 50%;
}

.page-head > * {
    position: relative;
    z-index: 1;
}

.page-kicker {
    color: #99F6E4;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.16em;
    text-transform: uppercase;
}

.page-head h1 {
    margin: 9px 0 8px;
    color: #FFFFFF;
    font-size: clamp(1.75rem, 3.4vw, 2.3rem);
    line-height: 1.1;
    font-weight: 780;
    letter-spacing: -0.035em;
}

.page-head p {
    max-width: 820px;
    margin: 0;
    color: #C9DBEA;
    font-size: 0.96rem;
    line-height: 1.7;
}

/* ---------- 小节标题 ---------- */
.section-heading {
    margin: 8px 0 14px;
}

.section-heading .kicker {
    color: var(--accent);
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
}

.section-heading h2 {
    margin: 6px 0 5px;
    color: var(--ink);
    font-size: 1.42rem;
    line-height: 1.25;
    font-weight: 760;
    letter-spacing: -0.025em;
}

.section-heading p {
    margin: 0;
    color: var(--muted);
    font-size: 0.9rem;
    line-height: 1.65;
}

/* ---------- 功能卡片 ---------- */
.feature-copy {
    min-height: 168px;
    padding: 3px 3px 2px;
}

.feature-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}

.feature-no {
    padding: 4px 9px;
    border: 1px solid #99F6E4;
    border-radius: 999px;
    background: #ECFEFF;
    color: #0F766E;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 0.69rem;
    font-weight: 700;
    letter-spacing: 0.06em;
}

.feature-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 42px;
    height: 42px;
    border-radius: 13px;
    background: linear-gradient(135deg, #E6FFFB 0%, #DBEAFE 100%);
    font-size: 1.3rem;
    line-height: 1;
}

.feature-copy h3 {
    margin: 11px 0 6px;
    color: var(--ink);
    font-size: 1.14rem;
    line-height: 1.3;
    font-weight: 730;
    letter-spacing: -0.015em;
}

.feature-copy p {
    margin: 0;
    color: #64748B;
    font-size: 0.89rem;
    line-height: 1.68;
}

.feature-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 12px;
}

.feature-tag {
    padding: 3px 8px;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    background: #F8FAFC;
    color: #475569;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 0.68rem;
}

.tag-cloud {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin: 4px 0 16px;
}

.tag-pill {
    display: inline-flex;
    align-items: center;
    padding: 5px 10px;
    border: 1px solid #99F6E4;
    border-radius: 999px;
    background: #ECFEFF;
    color: #115E59;
    font-size: 0.80rem;
    font-weight: 600;
    line-height: 1.25;
}

.keyword-list {
    display: flex;
    flex-direction: column;
    gap: 9px;
    margin-top: 14px;
}

.keyword-row {
    display: grid;
    grid-template-columns: 22px minmax(68px, 1fr) 72px 56px;
    gap: 8px;
    align-items: center;
}

.keyword-rank {
    color: #94A3B8;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 0.66rem;
}

.keyword-word {
    overflow: hidden;
    color: #20354D;
    font-size: 0.83rem;
    font-weight: 600;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.keyword-bar {
    height: 6px;
    overflow: hidden;
    border-radius: 999px;
    background: #E8EEF5;
}

.keyword-bar > span {
    display: block;
    height: 100%;
    border-radius: inherit;
    background: linear-gradient(90deg, #5EEAD4, #0F766E);
}

.keyword-weight {
    color: #64748B;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 0.68rem;
    text-align: right;
}

/* ---------- Streamlit 原生组件美化 ---------- */
section.main [data-testid="stVerticalBlockBorderWrapper"] {
    border: 1px solid var(--line) !important;
    border-radius: 18px !important;
    background: var(--card);
    box-shadow: 0 10px 28px rgba(15, 23, 42, 0.04);
}

/* 页面最外层的布局容器不是卡片，恢复透明，避免整页被白框包住 */
section.main > [data-testid="stAppViewBlockContainer"] > [data-testid="stVerticalBlockBorderWrapper"] {
    border: 0 !important;
    border-radius: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
}

[data-testid="stMetric"] {
    padding: 15px 18px;
    border: 1px solid var(--line);
    border-radius: 16px;
    background: var(--card);
    box-shadow: 0 8px 22px rgba(15, 23, 42, 0.035);
}

[data-testid="stMetricLabel"] {
    color: #718096;
    font-size: 0.8rem;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: var(--ink);
    font-size: 1.62rem;
    font-weight: 780;
    letter-spacing: -0.03em;
}

[data-testid="stMetricDelta"] {
    font-size: 0.75rem;
}

.stButton > button,
.stDownloadButton > button {
    border-radius: 11px;
    font-weight: 650;
    transition: transform 0.15s ease, box-shadow 0.15s ease, background 0.15s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-1px);
}

.stButton > button[kind="primary"] {
    border: 0;
    background: linear-gradient(135deg, #0F766E 0%, #0E7490 100%);
    box-shadow: 0 8px 18px rgba(15, 118, 110, 0.2);
}

.stButton > button[kind="secondary"],
.stDownloadButton > button {
    border: 1px solid #DCE5EF;
    background: #FFFFFF;
    color: #20354D;
}

.stTextInput input,
.stTextArea textarea,
[data-baseweb="select"] > div {
    border-color: #DCE5EF !important;
    border-radius: 12px !important;
}

.stTextArea textarea {
    line-height: 1.75;
}

[data-testid="stFileUploaderDropzone"] {
    border-radius: 14px;
    border-color: #CBD5E1;
    background: #F8FAFC;
}

[data-testid="stCode"] pre {
    border: 1px solid #DCE5EF;
    border-radius: 12px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 9px;
    padding: 7px 12px;
}

/* ---------- 空状态 / 提示框 ---------- */
.empty-state {
    padding: 34px 24px;
    border: 1px dashed #CBD5E1;
    border-radius: 18px;
    background: rgba(255, 255, 255, 0.62);
    text-align: center;
}

.empty-state .icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 54px;
    height: 54px;
    margin-bottom: 12px;
    border-radius: 16px;
    background: #ECFEFF;
    font-size: 1.55rem;
}

.empty-state h4 {
    margin: 0 0 6px;
    color: var(--ink);
    font-size: 1.03rem;
}

.empty-state p {
    max-width: 430px;
    margin: 0 auto;
    color: #64748B;
    font-size: 0.86rem;
    line-height: 1.65;
}

.callout {
    padding: 16px 18px;
    border: 1px solid #D5E7E4;
    border-left: 3px solid #0F766E;
    border-radius: 12px;
    background: #F0FDFA;
}

.callout b {
    display: block;
    margin-bottom: 5px;
    color: #115E59;
    font-size: 0.87rem;
}

.callout span {
    color: #3F5C5A;
    font-size: 0.82rem;
    line-height: 1.65;
}

.mini-note {
    color: #7B8A9E;
    font-size: 0.78rem;
    line-height: 1.65;
}

/* ---------- 密码强度 ---------- */
.pw-panel {
    padding: 20px 22px;
    border: 1px solid var(--line);
    border-radius: 18px;
    background: var(--card);
    box-shadow: 0 10px 28px rgba(15, 23, 42, 0.04);
}

.pw-label {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
    color: #64748B;
    font-size: 0.78rem;
}

.pw-label strong {
    color: var(--ink);
}

.pw-meter {
    height: 8px;
    overflow: hidden;
    border-radius: 999px;
    background: #E8EEF5;
}

.pw-meter > div {
    height: 100%;
    border-radius: 999px;
    transition: width 0.25s ease;
}

.pw-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 13px;
}

.pw-meta span {
    padding: 4px 8px;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    background: #F8FAFC;
    color: #475569;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 0.7rem;
}

/* ---------- 计算器 ---------- */
.calc-result {
    margin: 4px 0 12px;
    padding: 16px 18px;
    border: 1px solid #A7F3D0;
    border-radius: 14px;
    background: linear-gradient(135deg, #ECFDF5 0%, #F0FDFA 100%);
}

.calc-result .label {
    color: #047857;
    font-size: 0.73rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.calc-result .value {
    margin-top: 4px;
    color: #064E3B;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 1.85rem;
    font-weight: 700;
    letter-spacing: -0.04em;
    word-break: break-all;
}

.calc-result .expression {
    margin-top: 7px;
    color: #3F6B62;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 0.76rem;
    line-height: 1.6;
    word-break: break-all;
}

/* ---------- 页脚 ---------- */
.app-footer {
    margin-top: 38px;
    padding-top: 16px;
    border-top: 1px solid #E2EAF3;
    color: #94A3B8;
    font-size: 0.75rem;
    line-height: 1.7;
    text-align: center;
}

@media (max-width: 760px) {
    .block-container {
        padding-top: 1.4rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }
    .hero {
        padding: 30px 24px;
        border-radius: 20px;
    }
    .page-head {
        padding: 24px 22px;
        border-radius: 18px;
    }
    .hero h1 {
        font-size: 2.25rem;
    }
}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def esc(value: object) -> str:
    return html.escape(str(value))


def sidebar_brand() -> None:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="brand-mark">PY</div>
            <div class="brand-copy">
                <strong>多功能工具箱</strong>
                <span>Python Workbench</span>
            </div>
        </div>
        <div class="sidebar-rule"></div>
        """,
        unsafe_allow_html=True,
    )


def sidebar_note() -> None:
    st.markdown(
        """
        <div class="sidebar-note">
            <b>浏览器里直接使用</b>
            <span>无需安装软件。数据洞察、文本分析、密码生成与表达式计算都在当前页面完成。</span>
        </div>
        <div class="sidebar-foot">
            Python 3.12 · Streamlit 1.37<br>
            Pandas · Plotly · Jieba
        </div>
        """,
        unsafe_allow_html=True,
    )


def hero(
    kicker: str,
    title: str,
    description: str,
    chips: list[str],
) -> None:
    chip_html = "".join(
        f'<span class="chip"><span class="chip-dot"></span>{esc(chip)}</span>'
        for chip in chips
    )
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-kicker">{esc(kicker)}</div>
            <h1>{esc(title)}</h1>
            <p>{esc(description)}</p>
            <div class="hero-chips">{chip_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_header(kicker: str, title: str, description: str) -> None:
    st.markdown(
        f"""
        <div class="page-head">
            <div class="page-kicker">{esc(kicker)}</div>
            <h1>{esc(title)}</h1>
            <p>{esc(description)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_heading(kicker: str, title: str, description: str = "") -> None:
    description_html = f"<p>{esc(description)}</p>" if description else ""
    st.markdown(
        f"""
        <div class="section-heading">
            <div class="kicker">{esc(kicker)}</div>
            <h2>{esc(title)}</h2>
            {description_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def feature_card(
    number: str,
    icon: str,
    title: str,
    description: str,
    tags: list[str],
) -> None:
    tag_html = "".join(f'<span class="feature-tag">{esc(tag)}</span>' for tag in tags)
    st.markdown(
        f"""
        <div class="feature-copy">
            <div class="feature-top">
                <span class="feature-no">{esc(number)}</span>
                <span class="feature-icon">{icon}</span>
            </div>
            <h3>{esc(title)}</h3>
            <p>{esc(description)}</p>
            <div class="feature-tags">{tag_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def empty_state(icon: str, title: str, description: str) -> None:
    st.markdown(
        f"""
        <div class="empty-state">
            <div class="icon">{icon}</div>
            <h4>{esc(title)}</h4>
            <p>{esc(description)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def callout(title: str, text: str) -> None:
    st.markdown(
        f'<div class="callout"><b>{esc(title)}</b><span>{esc(text)}</span></div>',
        unsafe_allow_html=True,
    )


def app_footer() -> None:
    st.markdown(
        """
        <div class="app-footer">
            Built with Streamlit · Pandas · Plotly · Jieba　|　
            所有上传内容仅用于当前会话的即时分析
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_figure(fig, height: int = 400):
    """统一 Plotly 图表的透明背景、字体和配色。"""
    fig.update_layout(
        height=height,
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=PLOT_COLORS,
        font={
            "family": "Inter, PingFang SC, Microsoft YaHei, sans-serif",
            "color": "#24364B",
            "size": 13,
        },
        margin={"l": 16, "r": 16, "t": 34, "b": 16},
        hoverlabel={
            "bgcolor": "#0B1F33",
            "bordercolor": "#0B1F33",
            "font": {"color": "#FFFFFF", "size": 12},
        },
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "left",
            "x": 0,
        },
    )
    fig.update_xaxes(showgrid=False, linecolor="#DCE5EF", zeroline=False)
    fig.update_yaxes(gridcolor="#EDF2F7", linecolor="#DCE5EF", zeroline=False)
    return fig
