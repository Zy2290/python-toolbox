# 多功能工具箱 · Streamlit Web 版

一个可以直接在浏览器中使用的 Python 工作台，包含数据洞察、文本分析、随机密码生成和安全表达式计算四个模块。它是此前基于 tkinter 的「多功能工具箱」桌面版的 Web 升级版本。

![多功能工具箱首页](docs/screenshots/01_home.png)

## 功能模块

| 模块 | 功能 |
| --- | --- |
| 数据洞察 | 上传 CSV / Excel 或使用 288 条销售示例数据；清洗、筛选、统计与 Plotly 交互图表 |
| 文本分析 | Jieba 中文分词、中英文词频统计、停用词过滤、TF-IDF 关键词提取 |
| 密码生成 | 基于 `secrets` 的密码学安全随机密码，自定义字符集、排除易混淆字符、信息熵强度评估 |
| 表达式计算器 | 调度场算法 + 栈，不使用 `eval`，支持括号、乘方、一元负号和全角符号 |

## 本地运行

本机环境为 Anaconda Python 3.12.7。

```powershell
cd "C:\Users\zysc0922\Desktop\python实验报告\streamlit_workbench"
& "C:\Users\zysc0922\anaconda3\python.exe" -m streamlit run app.py
```

浏览器会自动打开 `http://localhost:8501`。

运行核心逻辑测试：

```powershell
& "C:\Users\zysc0922\anaconda3\python.exe" -m pytest tests -q
```

## 项目结构

```text
streamlit_workbench/
├── app.py                    # Streamlit 页面与交互
├── core/
│   ├── calculator.py         # 安全表达式解析（调度场算法）
│   ├── data.py               # 表格读取、清洗、聚合
│   ├── password.py           # 密码生成与强度评估
│   ├── text.py               # 中文分词、词频、关键词
│   └── ui.py                 # CSS、HTML 组件、Plotly 主题
├── data/sales.csv            # 内置销售示例数据
├── tests/                    # 核心逻辑测试
├── .streamlit/config.toml    # Streamlit 主题与服务配置
└── requirements.txt          # 云端部署依赖
```

## 部署到 Streamlit Community Cloud

1. 将本目录作为 GitHub 仓库根目录推送到 GitHub（建议公开仓库）。
2. 打开 <https://share.streamlit.io> 并用 GitHub 登录。
3. 点击 **Create app**，选择仓库、分支 `main`、入口文件 `app.py`。
4. 在 **Advanced settings** 中选择 Python `3.12`（与本地环境保持一致）。
5. 点击 **Deploy!**，等待构建完成后即可获得 `*.streamlit.app` 域名。

## 说明

- 全部业务逻辑在本地 Python 中运行，没有调用外部大模型或第三方 API。
- 上传的数据只在当前 Streamlit 会话中处理，不写入项目目录。
- 生成的历史密码只保存在浏览器会话状态里，刷新页面后清空。
