from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from core.text import SAMPLE_TEXT

APP_FILE = Path(__file__).resolve().parent.parent / "app.py"

PAGES = [
    "🏠 工作台首页",
    "📊 数据洞察",
    "📝 文本分析",
    "🔐 密码生成",
    "🧮 表达式计算器",
]


@pytest.fixture(scope="module")
def app():
    test_app = AppTest.from_file(str(APP_FILE), default_timeout=60)
    test_app.run()
    return test_app


@pytest.mark.parametrize("page", PAGES)
def test_pages_render(app, page):
    app.radio(key="nav").set_value(page).run()
    assert not app.exception
    assert app.radio(key="nav").value == page


def test_home_card_navigation(app):
    app.radio(key="nav").set_value(PAGES[0]).run()
    app.button(key="home_card_1").click().run()
    assert not app.exception
    assert app.radio(key="nav").value == "📝 文本分析"


def test_text_analysis_flow(app):
    app.radio(key="nav").set_value(PAGES[2]).run()
    app.text_area(key="text_input").set_value(SAMPLE_TEXT).run()
    assert not app.exception
    assert len(app.dataframe) >= 1
    markdown_text = "\n".join(element.value for element in app.markdown)
    assert "高频词" in markdown_text or "关键词" in markdown_text


def test_password_generation_flow(app):
    app.radio(key="nav").set_value(PAGES[3]).run()
    first = app.session_state["pw_current"]
    app.button(key="pw_generate").click().run()
    assert not app.exception
    assert app.session_state["pw_current"] != first
    assert len(app.session_state["pw_current"]) == app.slider(key="pw_length").value


def test_calculator_flow(app):
    app.radio(key="nav").set_value(PAGES[4]).run()
    assert not app.exception
    app.text_input(key="calc_expr").set_value("-2 ^ 2").run()
    assert not app.exception
    assert app.session_state["calc_result"]["result"] == "-4"

    app.button(key="calc_example_0").click().run()
    assert not app.exception
    assert app.session_state["calc_result"]["result"] == "13"


def test_data_page_renders_charts(app):
    app.radio(key="nav").set_value(PAGES[1]).run()
    assert not app.exception
    assert app.selectbox(key="chart_type_demo").value == "柱状图"
    app.selectbox(key="chart_type_demo").set_value("折线图").run()
    assert not app.exception
    app.selectbox(key="chart_type_demo").set_value("饼图").run()
    assert not app.exception
