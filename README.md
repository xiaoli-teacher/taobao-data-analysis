# 淘宝手机商品数据分析系统

基于 Django 的淘宝商品数据分析课程设计：对爬取到的淘宝手机商品数据进行爬取、展示、清洗、分类统计、可视化分析与模型预测。

## 功能模块

- 用户注册 / 登录
- 商品数据爬取（requests + BeautifulSoup，selenium 辅助）
- 数据展示与数据清洗
- 商品分类统计与可视化（matplotlib / seaborn / pyecharts）
- 机器学习模型预测（scikit-learn）
- Jupyter Notebook 分析记录（jupyter/ 目录）

## 技术栈

| 层次 | 技术 |
| --- | --- |
| 后端 | Django 5.1 |
| 数据处理 | pandas · numpy · scikit-learn |
| 可视化 | matplotlib · seaborn · pyecharts |
| 爬虫 | requests · BeautifulSoup4 · selenium |
| 数据库 | MySQL（见 taobaoProject/settings.py） |

## 快速开始

```bash
# 1. 创建虚拟环境并安装依赖
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt

# 2. 修改 taobaoProject/settings.py
#    SECRET_KEY 与数据库 PASSWORD 当前为占位符，请填入你自己的值

# 3. 初始化并运行
python manage.py migrate
python manage.py runserver
```

## 目录说明

- `myapp/`：Django 应用（views 含 home / login / scrape / analysis / model 等模块）
- `taobaoProject/`：Django 项目配置
- `jupyter/`：Jupyter 分析笔记本与数据文件
- `media/`：运行时生成的图表与上传文件
- `data_head.txt`：商品数据样例

## 安全说明

SECRET_KEY 与数据库密码已替换为占位符，真实值只保存在本地，请勿提交到仓库。
