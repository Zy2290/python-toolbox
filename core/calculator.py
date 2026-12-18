"""安全的表达式计算器。

这里没有使用 eval()。eval 会执行字符串里的任意 Python 代码，
用户输入 __import__("os").system(...) 这样的内容会带来安全风险。

实现分为三步：
    1. 词法分析 tokenize()：把字符串拆成数字、运算符和括号；
    2. 中缀转后缀 infix_to_postfix()：使用调度场算法（运算符栈）；
    3. 后缀求值 eval_postfix()：使用栈扫描逆波兰式并计算结果。

支持 + - * / % ^、小括号、小数和一元负号，也兼容中文全角的
“（）×÷＋－”以及“−”。
"""

from __future__ import annotations

import math
import re

NUMBER_RE = re.compile(r"\d+(?:\.\d+)?|\.\d+")
OPERATORS = "+-*/%^"

# 一元负号（u-）的优先级与乘方相同，但它是前缀运算符：
# 这样 -2^2 = -(2^2) = -4，而 2^-2 = 2^(-2) = 0.25。
PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "^": 3, "u-": 3}
RIGHT_ASSOC = {"^", "u-"}
FULLWIDTH = {
    "（": "(", "）": ")", "×": "*", "÷": "/", "＋": "+",
    "－": "-", "−": "-", "。": ".", "　": " ",
}
MAX_EXPRESSION_LENGTH = 200
MAX_EXPONENT = 512


def is_number(token: str) -> bool:
    """判断一个记号是不是数字。"""
    return token[0].isdigit() or token[0] == "."


def tokenize(expression: str) -> list[str]:
    """第一步：词法分析，把字符串拆成记号列表。"""
    if len(expression) > MAX_EXPRESSION_LENGTH:
        raise ValueError(f"表达式过长，最多支持 {MAX_EXPRESSION_LENGTH} 个字符")

    tokens: list[str] = []
    pos = 0
    while pos < len(expression):
        char = expression[pos]
        if char.isspace():
            pos += 1
            continue
        if char in FULLWIDTH:
            tokens.append(FULLWIDTH[char])
            pos += 1
            continue
        if char.isdigit() or char == ".":
            match = NUMBER_RE.match(expression, pos)
            if match is None:
                raise ValueError(f"无法识别的数字：{expression[pos:pos + 6]}")
            tokens.append(match.group())
            pos = match.end()
            continue
        if char in OPERATORS or char in "()":
            tokens.append(char)
            pos += 1
            continue
        raise ValueError(f"无法识别的字符：“{char}”")

    if not tokens:
        raise ValueError("表达式为空")
    return tokens


def infix_to_postfix(tokens: list[str]) -> list[str]:
    """第二步：用调度场算法把中缀表达式转成后缀表达式。"""
    output: list[str] = []
    stack: list[str] = []
    prev = None

    for token in tokens:
        if is_number(token):
            output.append(token)
        elif token == "(":
            stack.append(token)
        elif token == ")":
            while stack and stack[-1] != "(":
                output.append(stack.pop())
            if not stack:
                raise ValueError("括号不匹配，多了个右括号")
            stack.pop()
        elif token in "+-" and (prev is None or prev == "(" or prev in PRECEDENCE):
            if token == "-":
                stack.append("u-")
        else:
            while (
                stack
                and stack[-1] != "("
                and (
                    PRECEDENCE[stack[-1]] > PRECEDENCE[token]
                    or (
                        PRECEDENCE[stack[-1]] == PRECEDENCE[token]
                        and token not in RIGHT_ASSOC
                    )
                )
            ):
                output.append(stack.pop())
            stack.append(token)
        prev = token

    while stack:
        operator = stack.pop()
        if operator == "(":
            raise ValueError("括号不匹配，多了个左括号")
        output.append(operator)
    return output


def apply_operator(operator: str, left: float, right: float) -> float:
    """对一个二元运算求值。"""
    if operator == "+":
        return left + right
    if operator == "-":
        return left - right
    if operator == "*":
        return left * right
    if operator == "/":
        if right == 0:
            raise ValueError("除数不能为 0")
        return left / right
    if operator == "%":
        if right == 0:
            raise ValueError("取余运算的除数不能为 0")
        return left % right
    if operator == "^":
        if abs(right) > MAX_EXPONENT:
            raise ValueError(f"指数绝对值不能超过 {MAX_EXPONENT}")
        result = left ** right
        if isinstance(result, complex):
            raise ValueError("负数不能开偶次方")
        return result
    raise ValueError(f"未知的运算符：{operator}")


def eval_postfix(postfix: list[str]) -> float:
    """第三步：用栈计算后缀表达式的值。"""
    stack: list[float] = []
    for token in postfix:
        if is_number(token):
            stack.append(float(token))
        elif token == "u-":
            if not stack:
                raise ValueError("表达式不完整")
            stack.append(-stack.pop())
        else:
            if len(stack) < 2:
                raise ValueError("表达式不完整")
            right = stack.pop()
            left = stack.pop()
            stack.append(apply_operator(token, left, right))

    if len(stack) != 1:
        raise ValueError("表达式有误，请检查运算符和括号是否配对")
    return stack[0]


def format_result(value: float) -> str:
    """把结果格式化成易读字符串。"""
    if not math.isfinite(value):
        raise ValueError("结果超出可表示的范围")
    if abs(value) < 1e-12:
        value = 0.0
    if abs(value) < 1e15 and value == int(value):
        return str(int(value))
    return f"{value:.10g}"


def calculate(expression: str) -> tuple[str | None, str | None, list[str] | None]:
    """计算表达式，返回 ``(结果, 错误, 后缀表达式)``。"""
    try:
        postfix = infix_to_postfix(tokenize(expression))
        result = format_result(eval_postfix(postfix))
        return result, None, postfix
    except (ValueError, ZeroDivisionError, OverflowError) as error:
        return None, str(error), None
