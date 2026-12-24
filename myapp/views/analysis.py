from collections import Counter
from folium.plugins import HeatMap
from django.http import HttpResponse
import pandas as pd
from django.shortcuts import render
from django.conf import settings
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
import matplotlib
import os
from pyecharts import options as opts
from pyecharts.charts import Bar
import folium
from bokeh.plotting import figure
from bokeh.models import HoverTool, ColumnDataSource
from bokeh.resources import CDN
from bokeh.embed import file_html
from wordcloud import WordCloud
import jieba


#数据分析及可视化

# 商品价格分布分析
def price_analysis(request):
    # 获取文件路径：拼接 media 文件夹下的路径
    file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')

    # 读取 Excel 文件
    df = pd.read_excel(file_path)

    # 2. 确保 'category' 和 'Price' 列存在，并分析数据
    if 'category' not in df.columns or 'Price' not in df.columns:
        error_message = "数据缺少'category'或'Price'字段，请检查文件！"
        return render(request, 'price-analysis.html', {'error_message': error_message})

    # 3. 分组统计商品价格数据
    price_summary = df.groupby('category')['Price'].agg(['mean', 'max', 'min', 'median']).reset_index()
    price_summary.columns = ['类别', '平均价格', '最高价格', '最低价格', '中位价格']

    # 4. 将数值格式化为保留两位小数
    price_summary['平均价格'] = price_summary['平均价格'].round(2)
    price_summary['最高价格'] = price_summary['最高价格'].round(2)
    price_summary['最低价格'] = price_summary['最低价格'].round(2)
    price_summary['中位价格'] = price_summary['中位价格'].round(2)

    # 5. 将数据转换为HTML表格并添加右对齐样式
    table_html = price_summary.to_html(classes='table table-striped', index=False)

    # 使用正则替换所有 <td> 标签，添加 text-align: right 样式
    table_html = table_html.replace('<td>', '<td style="text-align: right;">')

    # 6. 完整代码展示（右侧源码）
    code_display = '''
import pandas as pd
file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')
df = pd.read_excel(file_path)

price_summary = df.groupby('category')['Price'].agg(['mean', 'max', 'min', 'median']).reset_index()
price_summary.columns = ['类别', '平均价格', '最高价格', '最低价格', '中位价格']
price_summary['平均价格'] = price_summary['平均价格'].round(2)
price_summary['最高价格'] = price_summary['最高价格'].round(2)
price_summary['最低价格'] = price_summary['最低价格'].round(2)
price_summary['中位价格'] = price_summary['中位价格'].round(2)

print(price_summary)
    '''

    # 7. 渲染页面
    context = {
        'table_html': table_html,
        'code_display': code_display,
        'conclusion': "不同类别的商品价格差异显著，表明它们在市场中具有不同的定位。某些类别（如电脑）价格范围非常宽，"
                      "可能包括多个消费层次。而其他类别（如数码相机、智能手表）则价格集中，主要针对中低端市场。根据这些价格数据，"
                      "商家和消费者可以根据自己的预算和需求作出选择。"
    }
    return render(request, 'price-analysis.html', context)
#matplotlib绘图
# 设置字体以支持中文显示
matplotlib.rcParams['font.sans-serif'] = ['Microsoft YaHei']
matplotlib.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
def price_chart(request):
    # 获取文件路径：拼接 media 文件夹下的路径
    file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')
    # 读取 Excel 文件并加载到 DataFrame 中
    df = pd.read_excel(file_path)
    # 3. 分组统计商品价格数据，计算每个商品类别的均值、最大值、最小值和中位数
    price_summary = df.groupby('category')['Price'].agg(['mean', 'max', 'min', 'median']).reset_index()
    # 图表 1: 商品类别价格分布（箱线图）
    fig, ax = plt.subplots(figsize=(10, 6))  # 创建一个 10x6 的图表
    sns.boxplot(x='category', y='Price', data=df, ax=ax)  # 绘制箱线图，类别为 x，价格为 y
    ax.set_title('商品类别价格分布', fontsize=16)  # 设置图表标题
    ax.set_xlabel('类别', fontsize=12)  # 设置 x 轴标签
    ax.set_ylabel('价格', fontsize=12)  # 设置 y 轴标签
    ax.set_ylim(0, 20000)  # 设置纵坐标的范围，限制最大值为 20000
    # 使用 tight_layout 来自动调整布局，避免标签被裁剪
    plt.tight_layout()
    # 将图表保存为图片并转换为 base64 编码，方便在网页中展示
    image_buffer = io.BytesIO()  # 使用 BytesIO 保存图片到内存中
    plt.savefig(image_buffer, format='png', bbox_inches='tight')  # 保存为 PNG 格式
    image_buffer.seek(0)  # 重置文件指针到开始位置
    image_data1 = base64.b64encode(image_buffer.getvalue()).decode('utf-8')  # 将图片数据转为 base64 编码
    plt.close()  # 关闭图表，释放资源
    # 绘图代码（图表1）
    chart_code1 = '''
    # 创建一个 10x6 的图表，fig 是图表对象，ax 是图表的轴
    fig, ax = plt.subplots(figsize=(10, 6))
    # 使用 seaborn 绘制箱线图，展示商品类别和价格之间的分布
    sns.boxplot(x='category', y='Price', data=df, ax=ax)
    # 设置图表的标题
    ax.set_title('商品类别价格分布', fontsize=16)
    # 设置 x 轴标签
    ax.set_xlabel('类别', fontsize=12)
    # 设置 y 轴标签
    ax.set_ylabel('价格', fontsize=12)
    # 设置 y 轴的显示范围，价格的最大值为 20000
    ax.set_ylim(0, 20000)
    # 使用 tight_layout 来自动调整布局，避免标签被裁剪
    plt.tight_layout()
    # 保存图表为图片并转换为 base64 编码，方便在网页中展示
    plt.savefig(image_buffer, format='png', bbox_inches='tight') 
    # 关闭当前图表，释放内存
    plt.close()
    '''

    # 图表 2: 商品类别的平均价格与中位价格对比（柱状图）
    fig2, ax2 = plt.subplots(figsize=(10, 6))  # 创建一个 10x6 的图表
    price_summary.set_index('category')[['mean', 'median']].plot(kind='bar', ax=ax2)  # 绘制柱状图
    ax2.set_title('商品类别的平均价格与中位价格对比', fontsize=16)  # 设置图表标题
    ax2.set_xlabel('类别', fontsize=12)  # 设置 x 轴标签
    ax2.set_ylabel('价格', fontsize=12)  # 设置 y 轴标签
    # 使用 tight_layout 来自动调整布局，避免标签被裁剪
    plt.tight_layout()
    # 将图表保存为图片并转换为 base64 编码，方便在网页中展示
    image_buffer2 = io.BytesIO()  # 使用 BytesIO 保存图片到内存中
    plt.savefig(image_buffer2, format='png', bbox_inches='tight')  # 保存为 PNG 格式
    image_buffer2.seek(0)  # 重置文件指针到开始位置
    image_data2 = base64.b64encode(image_buffer2.getvalue()).decode('utf-8')  # 转为 base64 编码
    plt.close()  # 关闭图表，释放资源
    # 绘图代码（图表2）
    chart_code2 = '''
    # 创建一个 10x6 的图表，fig2 是图表对象，ax2 是图表的轴
    fig2, ax2 = plt.subplots(figsize=(10, 6))
    # 绘制柱状图，展示商品类别的平均价格和中位价格
    price_summary.set_index('category')[['mean', 'median']].plot(kind='bar', ax=ax2)
    # 设置图表的标题
    ax2.set_title('商品类别的平均价格与中位价格对比', fontsize=16)
    # 设置 x 轴标签
    ax2.set_xlabel('类别', fontsize=12)
    # 设置 y 轴标签
    ax2.set_ylabel('价格', fontsize=12)
    # 使用 tight_layout 来自动调整布局，避免标签被裁剪
    plt.tight_layout()
    # 保存图表为图片并转换为 base64 编码，方便在网页中展示
    plt.savefig(image_buffer2, format='png', bbox_inches='tight')
    # 关闭当前图表，释放内存
    plt.close()
    '''

    # 渲染页面并传递图表数据
    context = {
        'chart1': image_data1,  # 图表1的base64编码
        'chart2': image_data2,  # 图表2的base64编码
        'chart_code1': chart_code1,  # 图表1的代码
        'chart_code2': chart_code2,  # 图表2的代码
        'conclusion': "根据分析，不同类别的商品价格差异显著，"
                      "表明它们在市场中具有不同的定位。某些类别（如电脑）价格范围非常宽，"
                      "可能包括多个消费层次。而其他类别（如数码相机、智能手表）则价格集中，"
                      "主要针对中低端市场。",
    }

    return render(request, 'price-analysis-chart.html', context)


#地理位置与销量的地域分布分析
def location_analysis(request):
    file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')
    df = pd.read_excel(file_path)

    # 提取 Location 字段前两个字符作为省份
    df['Province'] = df['Location'].str[:2]

    # 数据分析：按省份分组，计算总销量
    province_sales = df.groupby('Province')['Deal'].sum().reset_index()
    province_sales.columns = ['省份', '总销量']

    # 排序数据：从高到低
    province_sales = province_sales.sort_values(by='总销量', ascending=False).reset_index(drop=True)

    # 只展示前20个省份
    province_sales_top_20 = province_sales.head(20)

    # 分析结论
    top_regions = province_sales_top_20.head(3)['省份'].tolist()
    conclusion = f"根据分析，{', '.join(top_regions)}等地区的商品销量较高，可能与经济发达、市场需求大有关，同时这些地区的科技水平也相对较高。"

    # 分析代码（包括注释）
    code_display = '''
import pandas as pd
# 读取数据
file_path = "淘宝电子产品信息.xlsx"
df = pd.read_excel(file_path)
# 提取 Location 字段的前两个字符作为省份
df['Province'] = df['Location'].str[:2]
# 按省份分组，计算总销量
province_sales = df.groupby('Province')['Deal'].sum().reset_index()
province_sales.columns = ['省份', '总销量']
# 按照总销量降序排序
province_sales = province_sales.sort_values(by='总销量', ascending=False)
# 只展示前20个省份的数据
province_sales_top_20 = province_sales.head(20)
    '''

    context = {
        'province_sales': province_sales_top_20.to_dict(orient='records'),
        'code_display': code_display,
        'conclusion': conclusion
    }
    return render(request, 'location-analysis.html', context)
#pyecharts绘图-动态柱状图，热力图
def location_chart(request):
    # 读取 Excel 数据
    file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')
    df = pd.read_excel(file_path)

    # 提取省份和销量数据
    df['Province'] = df['Location'].str[:2]
    province_sales = df.groupby('Province')['Deal'].sum().reset_index()
    province_sales.columns = ['省份/直辖市', '总销量']

    # 前10省份柱状图
    top10_provinces = province_sales.sort_values(by='总销量', ascending=False).head(10)

    # --- 动态柱状图 ---
    bar = (
        Bar()
        .add_xaxis(top10_provinces['省份/直辖市'].tolist())
        .add_yaxis("总销量", top10_provinces['总销量'].tolist(), color='skyblue')
        .set_global_opts(
            title_opts=opts.TitleOpts(title="前10省份商品销量分布"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45)),
            yaxis_opts=opts.AxisOpts(name="总销量"),
            datazoom_opts=[opts.DataZoomOpts(), opts.DataZoomOpts(type_="inside")],
        )
    )
    bar_chart_path = os.path.join(settings.MEDIA_ROOT, "bar_chart.html")
    bar.render(bar_chart_path)

    # 创建省份坐标（经纬度）和名称映射
    province_coordinates = {
        '广东': [23.1291, 113.2644],
        '北京': [39.9042, 116.4074],
        '浙江': [29.1832, 119.6495],
        '上海': [31.2304, 121.4737],
        '江苏': [32.0603, 118.7969],
        '湖北': [30.5928, 114.3055],
        '江西': [28.6758, 115.9092],
        '山东': [36.6683, 118.0306],
        '河南': [34.7466, 113.6254],
        '四川': [30.6509, 104.0757],
        '湖南': [28.1941, 112.9823],
        '福建': [26.0753, 119.3062],
        '河北': [38.0428, 114.5149],
        '安徽': [31.8612, 117.2857],
        '辽宁': [41.8067, 123.4328],
        '广西': [22.8240, 108.3200],
        '山西': [37.8735, 112.5624],
        '天津': [39.3434, 117.3616],
        '重庆': [29.5630, 106.5516],
        '陕西': [34.2649, 108.9425],
        '香港': [22.3193, 114.1694],
        '贵州': [26.5783, 106.7139],
        '甘肃': [36.0614, 103.8342],
        '吉林': [43.8379, 125.3326],
        '黑龙江': [45.8038, 126.5349],
        '云南': [25.0453, 102.7097],
        '新疆': [43.7928, 87.6176],
        '台湾': [25.0330, 121.5654],
        '海南': [20.0174, 110.3486]
    }

    # 准备热力图数据
    heat_data = [
        [province_coordinates[province][0], province_coordinates[province][1], sales]
        for province, sales in zip(province_sales['省份/直辖市'], province_sales['总销量'])
        if province in province_coordinates
    ]

    # 创建 Folium 地图
    m = folium.Map(location=[35, 105], zoom_start=5)  # 中国的中心坐标

    # 添加热力图
    HeatMap(heat_data).add_to(m)

    # 保存地图为 HTML 文件
    map_path = os.path.join(settings.MEDIA_ROOT, 'heatmap.html')
    m.save(map_path)

    # 传递图表路径和结论给模板
    context = {
        'bar_chart_url': os.path.join(settings.MEDIA_URL, 'bar_chart.html'),
        'heatmap_url': os.path.join(settings.MEDIA_URL, 'heatmap.html'),
        'conclusion': """
            根据分析，不同省份的商品销量存在明显差异。广东和北京的销量远高于其他省份， 
            这可能与这些地区的经济水平、人口基数和消费需求密切相关。总体来看，东部沿海省份的销量较高，
            而西部省份则相对较低。通过热力图可以直观地看到销量较高的省份主要集中在东部和南部，尤其是广东。
        """
    }

    return render(request, 'location-chart.html', context)


# 商品价格与销量的相关性分析
def price_sales_correlation(request):
    """
    分析商品价格与销量的相关性，返回分析结果。
    """
    error_message = None  # 错误信息变量

    try:
        # 读取数据
        file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')
        df = pd.read_excel(file_path)

        # 检查数据列是否存在
        required_columns = ['category', 'Price', 'Deal']
        if not all(col in df.columns for col in required_columns):
            error_message = f"数据缺少必要的列：{', '.join(required_columns)}"
            df = pd.DataFrame()  # 空数据，避免后续代码出错
        else:
            # 整体相关性计算
            overall_corr = df[['Price', 'Deal']].corr().loc['Price', 'Deal']

            # 按类别计算相关系数
            category_corr_results = {}
            for category, group in df.groupby('category'):
                corr = group[['Price', 'Deal']].corr().loc['Price', 'Deal']
                category_corr_results[category] = corr
    except Exception as e:
        error_message = f"数据分析过程中出现错误: {str(e)}"
        overall_corr = None
        category_corr_results = {}

    # 分析结论
    if overall_corr is not None:
        overall_corr_formatted = f"{overall_corr:.2f}"
        correlation_type = "负" if overall_corr < 0 else "正"
        conclusion = f"""
        整体上，商品价格与销量之间的关系非常微弱。价格对销量的影响不明显，在不同类别中也没有呈现出强烈的正相关或负相关。这可能意味着：
        1.性价比可能是更重要的因素：尤其在一些类别（如手机、数码相机等），消费者可能更关注性能与价格的综合平衡，而不是单纯的价格或销量之间的关系。
        2.市场竞争与其他因素：销量受许多因素影响，如品牌、促销、市场需求等，而不仅仅是价格。
        整体分析结果显示，商品价格与销量之间的相关系数为 <strong>{overall_corr_formatted}</strong>，这表明价格与销量之间存在一定的{correlation_type}相关性。<br>
        按类别分析，以下是每个类别的相关系数： 
        """
        for category, corr in category_corr_results.items():
            conclusion += f"<br>{category} 类别: 相关系数为 <strong>{corr:.2f}</strong>"
    else:
        conclusion = "数据分析失败，无法得出相关性结论。"

    # 传递上下文给模板
    analysis_code = """
# 计算整体相关系数
overall_corr = df[['Price', 'Deal']].corr().loc['Price', 'Deal']

# 按类别计算相关系数
category_corr_results = {}
for category, group in df.groupby('category'):
    corr = group[['Price', 'Deal']].corr().loc['Price', 'Deal']
    category_corr_results[category] = corr
    """
    context = {
        'error_message': error_message,
        'overall_corr': overall_corr if not error_message else None,
        'category_corr_results': category_corr_results if not error_message else None,
        'conclusion': conclusion,
        'analysis_code': analysis_code
    }
    return render(request, 'price-sales-analysis.html', context)
#bokeh绘图_动态散点图
def price_sales_plots(request):
    """
    绘制商品价格与销量的动态散点图，并展示图表与分析结论。
    """
    error_message = None  # 错误信息变量
    overall_scatter_html = None  # 确保变量初始化
    category_plots = []  # 确保类别图表变量初始化
    conclusion = ""  # 默认结论为空

    try:
        # 读取数据
        file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')
        df = pd.read_excel(file_path)

        # 检查数据列
        required_columns = ['category', 'Price', 'Deal']
        if not all(col in df.columns for col in required_columns):
            error_message = f"数据缺少必要的列：{', '.join(required_columns)}"
            df = pd.DataFrame()  # 空数据占位，避免后续代码出错

        else:
            # ================= 整体散点图 ==================
            source = ColumnDataSource(df)
            overall_scatter = figure(
                title="整体商品价格与销量的动态散点图",
                x_axis_label="价格 (Price)",
                y_axis_label="销量 (Deal)",
                width=800,  # 使用width替代plot_width
                height=600,  # 使用height替代plot_height
                tools="pan,zoom_in,zoom_out,reset,save"
            )

            # 添加悬停工具提示
            hover = HoverTool(tooltips=[("价格", "@Price"), ("销量", "@Deal"), ("类别", "@Category")])
            overall_scatter.add_tools(hover)

            # 绘制散点图
            overall_scatter.circle('Price', 'Deal', size=8, color='skyblue', alpha=0.6, source=source)

            # 保存整体散点图
            overall_scatter_html = file_html(overall_scatter, CDN, "整体散点图")

            # ================= 按类别散点图 ==================
            for category, group in df.groupby('category'):
                category_source = ColumnDataSource(group)
                p = figure(
                    title=f"{category} 类别: 动态散点图",
                    x_axis_label="价格 (Price)",
                    y_axis_label="销量 (Deal)",
                    width=800,  # 使用width替代plot_width
                    height=600,  # 使用height替代plot_height
                )

                # 添加悬停工具
                p.add_tools(HoverTool(tooltips=[("价格", "@Price"), ("销量", "@Deal")]))
                p.circle('Price', 'Deal', size=8, color='orange', alpha=0.6, source=category_source)

                # 保存类别散点图
                category_html = file_html(p, CDN, f"{category} 类别散点图")
                category_plots.append((category, category_html))

            # 分析结论
            conclusion = """
                从散点图分析可以看出：<br>
                - 整体来看，价格较低的商品销量普遍较高，显示出消费者对高性价比商品的需求更为旺盛。<br>
                - 在部分类别中，中等价格区间（2000-4000 元）的商品也有较好的销量，说明价格和销量之间存在非线性关系。<br>
                - 进一步针对不同类别分析，可以帮助我们定位不同价格段的市场需求。
            """

    except Exception as e:
        error_message = f"数据分析过程中出现错误: {str(e)}"
        overall_scatter_html = None
        category_plots = []
        conclusion = ""

    # 渲染图表页面
    context = {
        'error_message': error_message,
        'overall_scatter_html': overall_scatter_html,
        'category_plots': category_plots,
        'conclusion': conclusion
    }

    return render(request, 'price-sales-plots.html', context)


# 店铺销量与商品数量分析
def store_sales_analysis(request):
    """
    展示店铺销量和商品数量的分析结果。
    """
    global code_display
    error_message = None  # 错误信息初始化
    top_shops_dict = []   # 初始化空列表

    try:
        # 读取数据文件
        file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')
        df = pd.read_excel(file_path)

        # 确保数据包含必要的列
        if 'Shop' not in df.columns or 'Deal' not in df.columns or 'title' not in df.columns:
            raise ValueError("数据缺少必要的列：Shop, Deal, title")

        # 按店铺分组，统计商品数量和总销量
        shop_stats = df.groupby('Shop').agg(
            total_sales=pd.NamedAgg(column='Deal', aggfunc='sum'),
            product_count=pd.NamedAgg(column='title', aggfunc='count')
        ).reset_index()

        # 按销量排序并取前10名店铺
        top_shops = shop_stats.sort_values(by='total_sales', ascending=False).head(10)

        # 将 DataFrame 转换为字典列表
        top_shops_dict = top_shops.to_dict(orient='records')

        # 分析代码展示
        code_display = '''
import pandas as pd

# 加载数据
file_path = "淘宝电子产品信息.xlsx"
df = pd.read_excel(file_path)

# 按店铺分组，统计总销量和商品数量
shop_stats = df.groupby('Shop').agg(
    total_sales=pd.NamedAgg(column='Deal', aggfunc='sum'),
    product_count=pd.NamedAgg(column='title', aggfunc='count')
).reset_index()

# 获取销量排名前10的店铺
top_shops = shop_stats.sort_values(by='total_sales', ascending=False).head(10)
print(top_shops)
        '''

    except Exception as e:
        error_message = f"数据分析过程中出现错误: {str(e)}"

    # 渲染上下文传递给模板
    context = {
        'error_message': error_message,
        'top_shops': top_shops_dict if not error_message else None,
        'code_display': code_display if not error_message else None,
        'conclusion': """
            通过分析，可以发现某些大品牌官方旗舰店不仅商品数量多，而且销量遥遥领先。
            这些店铺的商品数量和销量密切相关，且具有较强的市场竞争力。
        """
    }

    return render(request, 'store-sales-analysis.html', context)
#seaborn绘图
def store_sales_plot(request):
    """
    展示店铺销量和商品数量的可视化图表。
    """
    try:
        # 读取数据
        file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')
        df = pd.read_excel(file_path)

        # 按店铺分组，统计商品数量和总销量
        shop_stats = df.groupby('Shop').agg(
            total_sales=pd.NamedAgg(column='Deal', aggfunc='sum'),
            product_count=pd.NamedAgg(column='title', aggfunc='count')
        ).reset_index()

        # 按销量排序并取前10名
        top_shops = shop_stats.sort_values(by='total_sales', ascending=False).head(10)

        # 绘制条形图
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.barplot(x='total_sales', y='Shop', data=top_shops, hue='Shop', palette='Blues_d', ax=ax, legend=False)
        ax.set_title('销量排名前10的店铺')
        ax.set_xlabel('总销量')
        ax.set_ylabel('店铺')
        plt.tight_layout()

        # 保存图像到内存并返回响应
        img_buf = io.BytesIO()
        plt.savefig(img_buf, format='png')
        img_buf.seek(0)
        plt.close()

        image_data = base64.b64encode(img_buf.getvalue()).decode('utf-8')

        # 渲染页面并传递图表数据
        context = {
            'chart': image_data,
            'conclusion': """
                通过分析，可以发现某些店铺的销量在市场上遥遥领先，反映了这些店铺强大的竞争力，其中这些店铺主要是旗舰店或者专卖店，这说明人们对官方店铺还是比较信赖。
            """
        }

        return render(request, 'store-sales-plot.html', context)

    except Exception as e:
        return HttpResponse(f"数据绘图过程中出现错误: {str(e)}", status=500)


# 商品标题关键词与销量关系分析
def keyword_sales_analysis(request):
    """
    分析商品标题中的关键词与销量，展示前20关键词的销量数据表。
    """
    error_message = None
    keyword_data = []

    try:
        # 读取数据
        file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')
        df = pd.read_excel(file_path)

        # 确保数据包含所需列
        if 'title' not in df.columns or 'Deal' not in df.columns:
            raise ValueError("数据缺少必要的列：title 和 Deal")

        # 提取关键词与销量统计
        titles = df['title'].dropna().tolist()
        sales = df['Deal'].tolist()

        keywords_counter = Counter()
        for i, title in enumerate(titles):
            words = jieba.lcut(title)  # 分词
            for word in words:
                if len(word) > 1:  # 过滤单字
                    keywords_counter[word] += sales[i]

        # 转换为 DataFrame 并排序，取前20个关键词
        keyword_stats = pd.DataFrame(keywords_counter.items(), columns=['keyword', 'total_sales'])
        keyword_stats = keyword_stats.sort_values(by='total_sales', ascending=False).head(20)
        keyword_data = keyword_stats.to_dict(orient='records')

    except Exception as e:
        error_message = f"数据分析过程中出现错误: {str(e)}"

    context = {
        'error_message': error_message,
        'keyword_data': keyword_data,
    }
    return render(request, 'keyword_sales_analysis.html', context)
#绘图
def keyword_sales_charts(request):
    """
    生成关键词销量的词云图和柱状图。
    """
    error_message = None
    wordcloud_image_path = None
    bar_chart_image_path = None

    try:
        # 读取数据
        file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')
        df = pd.read_excel(file_path)

        # 提取关键词与销量统计
        titles = df['title'].dropna().tolist()
        sales = df['Deal'].tolist()

        keywords_counter = Counter()
        for i, title in enumerate(titles):
            words = jieba.lcut(title)
            for word in words:
                if len(word) > 1:
                    keywords_counter[word] += sales[i]

        # 词云图
        wordcloud = WordCloud(font_path="simhei.ttf", width=800, height=400, background_color='white')
        wordcloud.generate_from_frequencies(keywords_counter)
        wordcloud_image_path = os.path.join(settings.MEDIA_ROOT, 'wordcloud_sales.png')
        wordcloud.to_file(wordcloud_image_path)

        # 柱状图
        keyword_stats = pd.DataFrame(keywords_counter.items(), columns=['keyword', 'total_sales'])
        keyword_stats = keyword_stats.sort_values(by='total_sales', ascending=False).head(20)

        plt.figure(figsize=(10, 6))
        sns.barplot(x='total_sales', y='keyword', data=keyword_stats, palette='Blues_d')
        plt.title('关键词与销量关系分析')
        plt.xlabel('总销量')
        plt.ylabel('关键词')
        plt.tight_layout()

        bar_chart_image_path = os.path.join(settings.MEDIA_ROOT, 'keyword_sales_bar.png')
        plt.savefig(bar_chart_image_path)
        plt.close()

    except Exception as e:
        error_message = f"图表生成过程中出现错误: {str(e)}"

    context = {
        'error_message': error_message,
        'wordcloud_image': 'media/wordcloud_sales.png' if wordcloud_image_path else None,
        'bar_chart_image': 'media/keyword_sales_bar.png' if bar_chart_image_path else None,
    }
    return render(request, 'keyword_sales_charts.html', context)


# 包邮状态与销量影响分析
def shipping_sales_analysis(request):
    """
    视图1: 展示包邮状态与销量的分析结果，包括数据表和结论
    """
    error_message = None
    try:
        # 读取数据
        file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')
        df = pd.read_excel(file_path)

        # 分组统计：总销量、平均销量、商品数
        shipping_stats = df.groupby('IsPostFree').agg(
            total_sales=pd.NamedAgg(column='Deal', aggfunc='sum'),
            avg_sales=pd.NamedAgg(column='Deal', aggfunc='mean'),
            count=pd.NamedAgg(column='Deal', aggfunc='count')
        ).reset_index()

        # 转换为字典形式
        shipping_data = shipping_stats.to_dict(orient='records')

        # 分析结论
        if len(shipping_stats) >= 2:
            free_shipping_sales = shipping_stats[shipping_stats['IsPostFree'] == '包邮']['total_sales'].values[0]
            non_free_shipping_sales = shipping_stats[shipping_stats['IsPostFree'] != '包邮']['total_sales'].values[0]

            if free_shipping_sales > non_free_shipping_sales:
                conclusion = "包邮商品的销量远高于非包邮商品，消费者更倾向于选择包邮商品。"
            else:
                conclusion = "非包邮商品的销量高于包邮商品，表明包邮对消费者影响不大。"
        else:
            conclusion = "数据不足，无法判断包邮状态对销量的影响。"

    except Exception as e:
        error_message = f"数据分析过程中出现错误: {str(e)}"
        shipping_data = []
        conclusion = None

    context = {
        'error_message': error_message,
        'shipping_data': shipping_data,
        'conclusion': conclusion,
    }
    return render(request, 'shipping-sales-analysis.html', context)
#绘图
def shipping_sales_charts(request):
    """
    视图2: 展示包邮状态与销量的图表，包括柱状图和饼图
    """
    error_message = None
    try:
        # 读取数据
        file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')
        df = pd.read_excel(file_path)

        # 分组统计：总销量
        shipping_stats = df.groupby('IsPostFree').agg(
            total_sales=pd.NamedAgg(column='Deal', aggfunc='sum')
        ).reset_index()

        # 绘制柱状图
        bar_chart_path = os.path.join(settings.MEDIA_ROOT, 'bar_chart.png')
        shipping_stats.plot(kind='bar', x='IsPostFree', y='total_sales', color=['skyblue', 'lightgreen'])
        plt.title('包邮状态与总销量柱状图')
        plt.xlabel('包邮状态')
        plt.ylabel('总销量')
        plt.xticks(rotation=0)
        plt.savefig(bar_chart_path)
        plt.close()

        # 绘制饼图
        pie_chart_path = os.path.join(settings.MEDIA_ROOT, 'pie_chart.png')
        shipping_stats.set_index('IsPostFree')['total_sales'].plot.pie(
            autopct='%1.1f%%', startangle=90, colors=['skyblue', 'lightgreen'])
        plt.title('包邮状态与总销量饼图')
        plt.ylabel('')  # 去掉 Y 轴标签
        plt.savefig(pie_chart_path)
        plt.close()

    except Exception as e:
        error_message = f"图表生成过程中出现错误: {str(e)}"
        bar_chart_path = None
        pie_chart_path = None

    context = {
        'error_message': error_message,
        'bar_chart_path': '/media/bar_chart.png' if not error_message else None,
        'pie_chart_path': '/media/pie_chart.png' if not error_message else None,
        'chart_description': """
            柱状图展示了包邮与非包邮商品的总销量对比，可以看出包邮商品销量远高于非包邮商品。
            饼图则展示了包邮商品在总销量中的占比，表明包邮商品对消费者吸引力更大。
        """,
        'conclusion': """
            包邮商品的销量远高于非包邮商品，说明包邮是消费者购买商品的重要因素之一。
        """
    }
    return render(request, 'shipping-sales-charts.html', context)

