"""中文分词、词频统计与关键词提取。"""

from __future__ import annotations

import logging
import re
from collections import Counter
from dataclasses import dataclass

import jieba
import jieba.analyse
import pandas as pd

jieba.setLogLevel(logging.WARNING)

CN_TOKEN_RE = re.compile(r"^[\u4e00-\u9fff]+$")
EN_TOKEN_RE = re.compile(r"^[a-z][a-z'-]*$")
EN_WORD_RE = re.compile(r"[A-Za-z][A-Za-z'-]*")
CN_CHAR_RE = re.compile(r"[\u4e00-\u9fff]")
SENTENCE_RE = re.compile(r"[^。！？!?\.]+[。！？!?\.]?")

SAMPLE_TEXT = """Python 是一门简洁、强大的编程语言。它在数据分析、人工智能、Web 开发和自动化办公等领域都有广泛应用。
数据分析通常包括数据采集、数据清洗、统计分析和可视化展示。Pandas 适合处理表格数据，NumPy 擅长数值计算，Plotly 可以制作交互式图表。
一个好的数据分析项目，不仅需要熟练使用工具，更需要理解业务问题。先明确目标，再检查数据质量，最后用清晰的图表讲出结论。

Python is easy to learn and widely used in data science. With the right tools, we can turn raw data into useful insights.
Data cleaning is an important step before analysis. Clear charts help people understand data quickly and make better decisions."""

STOPWORDS = {
    # 中文高频虚词
    "的", "了", "是", "在", "和", "我", "有", "就", "不", "人", "都", "一", "上",
    "也", "很", "到", "说", "要", "去", "你", "会", "着", "看", "好", "这", "那",
    "与", "及", "其", "为", "对", "里", "中", "大", "小", "多", "个", "之", "而",
    "把", "被", "让", "给", "还", "只", "出", "没", "可以", "这个", "那个", "一个",
    "一些", "什么", "怎么", "因为", "所以", "但是", "如果", "而且", "然后", "还是",
    "就是", "没有", "不是", "这些", "那些", "我们", "你们", "他们", "自己", "已经",
    "非常", "比较", "能够", "通过", "进行", "使用", "需要", "可能", "以及", "其中",
    "由于", "从而", "对于", "关于", "一种", "各种", "同时", "此外", "例如", "比如",
    "包括", "主要", "不同", "重要", "更加", "不仅", "而且", "或者", "时候", "起来",
    "以下", "以上", "方面", "相关", "提供", "支持", "帮助", "学习", "我们", "它们",
    "它", "他", "她", "你", "我", "很", "更", "最", "还", "并", "且", "或", "及",
    # 英文高频停用词
    "the", "a", "an", "and", "or", "but", "if", "of", "to", "in", "on", "at",
    "for", "with", "is", "are", "was", "were", "be", "been", "being", "it",
    "this", "that", "these", "those", "as", "by", "from", "not", "no", "you",
    "your", "i", "we", "they", "he", "she", "his", "her", "my", "our", "so",
    "do", "does", "did", "have", "has", "had", "will", "would", "can", "could",
    "there", "here", "than", "then", "too", "very", "s", "t", "us", "into",
    "before", "after", "about", "also", "such", "its", "their", "them", "when",
    "which", "who", "what", "how", "why", "where", "all", "any", "each", "more",
}


@dataclass
class TextResult:
    stats: dict[str, int]
    frequencies: pd.DataFrame
    keywords: pd.DataFrame
    total_tokens: int


def extract_tokens(text: str, min_len: int = 2, drop_stopwords: bool = True) -> list[str]:
    """用 jieba 分词，只保留中文词和英文单词。"""
    tokens: list[str] = []
    for raw in jieba.lcut(text):
        token = raw.strip().lower()
        if not token:
            continue
        if CN_TOKEN_RE.fullmatch(token):
            if len(token) >= min_len and not (drop_stopwords and token in STOPWORDS):
                tokens.append(token)
        elif EN_TOKEN_RE.fullmatch(token):
            if len(token) >= 2 and not (drop_stopwords and token in STOPWORDS):
                tokens.append(token)
    return tokens


def analyze_text(
    text: str, top_n: int = 20, min_len: int = 2, drop_stopwords: bool = True
) -> TextResult:
    """生成文本概览、词频表和 TF-IDF 关键词。"""
    tokens = extract_tokens(text, min_len=min_len, drop_stopwords=drop_stopwords)
    counts = Counter(tokens)

    token_type = {
        "中": "中文",
        "英": "英文",
    }
    rows = []
    for word, count in counts.most_common():
        rows.append(
            {
                "词语": word,
                "类型": token_type["中" if CN_TOKEN_RE.fullmatch(word) else "英"],
                "次数": count,
                "占比": count / len(tokens) if tokens else 0.0,
            }
        )
    frequencies = pd.DataFrame(rows, columns=["词语", "类型", "次数", "占比"])

    keyword_rows = []
    for word, weight in jieba.analyse.extract_tags(text, topK=40, withWeight=True):
        normalized = word.strip().lower()
        if not normalized:
            continue
        if drop_stopwords and normalized in STOPWORDS:
            continue
        if len(normalized) < min_len:
            continue
        keyword_rows.append({"关键词": word, "权重": round(float(weight), 4)})
        if len(keyword_rows) >= 12:
            break
    keywords = pd.DataFrame(keyword_rows, columns=["关键词", "权重"])

    sentences = [part for part in SENTENCE_RE.findall(text) if part.strip()]
    stats = {
        "总字符数": len(text),
        "中文字符数": len(CN_CHAR_RE.findall(text)),
        "英文单词数": len(EN_WORD_RE.findall(text)),
        "行数": text.count("\n") + 1 if text else 0,
        "句子数": len(sentences),
        "有效词条数": len(tokens),
        "不同词条数": len(counts),
    }

    return TextResult(
        stats=stats,
        frequencies=frequencies.head(top_n) if top_n else frequencies,
        keywords=keywords,
        total_tokens=len(tokens),
    )
