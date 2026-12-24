import json
import os
from random import random
import time
import random
import re
import openpyxl as op
import pandas as pd
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_protect
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pyquery import PyQuery as pq
from taobaoProject import settings

#爬虫代码展示
def crawler_code_display(request):
    return render(request, 'crawler_code_display.html')
#爬虫
@csrf_protect
def start_scraping(request):
    if request.method == 'POST':
        global count
        count=1
        try:
            # 获取请求体中的JSON数据
            data = json.loads(request.body)
            # 获取前端提交的参数
            keyword = data.get('keyword')
            page_start = data.get('pageStart')
            page_end = data.get('pageEnd')

            # 打印接收到的参数
            print(f"Received params - keyword: {keyword}, pageStart: {page_start}, pageEnd: {page_end}")

            if not keyword or not page_start or not page_end:
                return JsonResponse({'status': 'error', 'message': '缺少必要的参数！'})

            # 转换为整数
            page_start = int(page_start)
            page_end = int(page_end)
            # 初始化爬虫逻辑
            # count = 1  # 写入Excel商品计数
            options = webdriver.ChromeOptions()
            options.add_experimental_option("excludeSwitches", ['enable-automation'])
            user_agents = [
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36",
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/87.0.4280.88 Safari/537.36",
                "Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            ]
            options.add_argument(f"user-agent={random.choice(user_agents)}")
            driver = webdriver.Chrome(options=options)
            # # 反爬机制
            # driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument",
            #                        {
            #                            "source": """Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"""})
            driver.get('https://www.taobao.com')
            driver.maximize_window()
            wait = WebDriverWait(driver, 10)

            # 存储抓取的数据
            scraped_data = []

            # 输入“关键词”，搜索
            def search_goods(keyword):
                try:
                    print("正在搜索: {}".format(keyword))
                    input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "#q")))
                    submit = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '#J_TSearchForm > div.search-button > button')))
                    input.send_keys(keyword)
                    submit.click()
                    time.sleep(random.uniform(2, 5))
                    print("搜索完成！")
                except Exception as exc:
                    print("search_goods函数错误！")

            # 翻页至第pageStart页
            def turn_pageStart():
                try:
                    print("正在翻转:第{}页".format(page_start))
                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(random.uniform(3, 6))
                    #空值输入
                    pageInput = wait.until(EC.presence_of_element_located(
                        (By.XPATH, '//*[@id="search-content-leftWrap"]/div[3]/div[4]/div/div/span[3]/input')))
                    pageInput.send_keys(page_start)
                    #确定
                    admit = wait.until(EC.element_to_be_clickable(
                        (By.XPATH, '//*[@id="search-content-leftWrap"]/div[3]/div[4]/div/div/button[3]')))
                    admit.click()
                    print("已翻至:第{}页".format(page_start))
                except Exception as exc:
                    print("turn_pageStart函数错误！")

            # 获取每一页的商品信息
            def get_goods(page):
                try:
                    global count
                    print(f"正在爬取第{page}页的数据...")
                    # 获取html网页
                    html = driver.page_source
                    doc = pq(html)
                    # 提取所有商品的共同父元素的类选择器
                    items = doc('div.content--CUnfXXxv > div > div').items()
                    for item in items:
                        # 商品信息提取
                        title = item.find('.title--qJ7Xg_90 span').text()
                        price_int = item.find('.priceInt--yqqZMJ5a').text()
                        price_float = item.find('.priceFloat--XpixvyQ1').text()
                        price = float(f"{price_int}{price_float}") if price_int and price_float else 0.0
                        deal = item.find('.realSales--XZJiepmt').text()
                        location = item.find('.procity--wlcT2xH9 span').text()
                        shop = item.find('.shopNameText--DmtlsDKm').text()
                        postText = item.find('.subIconWrapper--Vl8zAdQn').text()
                        postText = "包邮" if "包邮" in postText else "/"
                        t_url = item.find('.doubleCardWrapperAdapt--mEcC7olq').attr('href')
                        shop_url = item.find('.TextAndPic--grkZAtsC a').attr('href')
                        img_url = item.find('.mainPicAdaptWrapper--V_ayd2hD img').attr('src')
                        style_list = item('div.abstractWrapper--whLX5va5 > div').items()
                        style = [s('div.descBox--RunOO4S3 > span').text() for s in style_list if
                                 s('div.descBox--RunOO4S3 > span').text()]

                        # 保存爬取的商品信息
                        scraped_data.append({
                            'page': page,
                            'num': count - 1,
                            'title': title,
                            'price': price,
                            'deal': deal,
                            'location': location,
                            'shop': shop,
                            'postText': postText,
                            't_url': t_url,
                            'shop_url': shop_url,
                            'img_url': img_url,
                            'style': style
                        })

                        # 写入Excel
                        wb.cell(row=count, column=1, value=page)  # 页码
                        wb.cell(row=count, column=2, value=count - 1)  # 序号
                        wb.cell(row=count, column=3, value=title)  # 标题
                        wb.cell(row=count, column=4, value=price)  # 价格
                        wb.cell(row=count, column=5, value=deal)  # 交易量
                        wb.cell(row=count, column=6, value=location)  # 地理位置
                        wb.cell(row=count, column=7, value=shop)  # 店铺名称
                        wb.cell(row=count, column=8, value=postText)  # 是否包邮
                        wb.cell(row=count, column=9, value=t_url)  # 商品链接
                        wb.cell(row=count, column=10, value=shop_url)  # 商铺链接
                        wb.cell(row=count, column=11, value=img_url)  # 图片链接
                        for i in range(len(style)):
                            wb.cell(row=count, column=12 + i, value=style[i])  # 风格
                        count += 1  # 下一行

                    # 每次爬取后，休息3到5秒，模拟人工操作
                    time.sleep(random.uniform(3, 8))

                except Exception as exc:
                    print(f"获取第{page}页商品数据时出错：{exc}")

            # 翻页函数
            def page_turning(page_number):
                try:
                    print(f"正在翻页: 第{page_number}页")
                    # 强制等待2秒后翻页
                    time.sleep(random.uniform(3, 10))  # 增加随机时间，模拟人工
                    # 找到“下一页”的按钮
                    submit = wait.until(EC.element_to_be_clickable(
                        (By.XPATH, '//*[@id="search-content-leftWrap"]/div[3]/div[4]/div/div/button[2]')))
                    submit.click()
                    # 判断页数是否相等
                    wait.until(EC.text_to_be_present_in_element(
                        (By.XPATH, '//*[@id="search-content-leftWrap"]/div[3]/div[4]/div/div/span[1]/em'),
                        str(page_number)))
                    print(f"已翻至: 第{page_number}页")
                except Exception as exc:
                    print(f"翻页到第{page_number}页时出错：{exc}")
                    time.sleep(5)  # 等待几秒后重试

            # 爬虫main函数
            def Crawer_main():
                try:
                    # 搜索商品
                    search_goods(keyword)
                    # 判断pageStart是否为第1页
                    if page_start != 1:
                        turn_pageStart()
                    # 爬取PageStart的商品信息
                    get_goods(page_start)
                    # 从PageStart+1爬取到PageEnd
                    for i in range(page_start + 1, page_end + 1):
                        page_turning(i)
                        get_goods(i)
                except Exception as exc:
                    print(f"爬取过程中出错：{exc}")

            # 创建新的Excel文件
            try:
                ws = op.Workbook()
                wb = ws.create_sheet(index=0)
                title_list = ['Page', 'Num', 'title', 'Price', 'Deal', 'Location', 'Shop', 'IsPostFree', 'Title_URL',
                            'Shop_URL', 'Img_URL', 'Style_1', 'Style_2', 'Style_3']
                for i in range(len(title_list)):
                    wb.cell(row=count, column=i + 1, value=title_list[i])
                count += 1
            except Exception as exc:
                return JsonResponse({'status': 'error', 'message': f'创建Excel文件时出错：{exc}'})

            Crawer_main()

            # 保存Excel文件
            data = time.strftime('%Y%m%d-%H%M', time.localtime(time.time()))
            filename = f"{keyword}_No.{page_start}~{page_end}_{data}_FromTB.xlsx"
            ws.save(f"media/{filename}")
            print(f"{filename} 存储成功~")

            return JsonResponse({'status': 'success', 'file_url': f'/media/{filename}','scraped_data':scraped_data})
        except Exception as exc:
            print(f"Error: {exc}")
            return JsonResponse({'status': 'error', 'message': f'爬取过程中出错：{exc}'})
    else:
        # GET 请求时渲染页面
        return render(request, 'scrape.html')

#清洗
# 数据清洗视图
def data_cleaning(request):
    def clean_data(file_path):
        # 读取 Excel 文件
        df = pd.read_excel(file_path)
        # 删除整行数据相同的行，只保留一行
        df = df.drop_duplicates(keep='first')
        # 删除指定列
        df = df.drop(columns=['Page', 'Num'])
        # 删除 title, Price, Location 列中存在空值的整行
        df = df.dropna(subset=['title', 'Price', 'Location'])
        # 只保留价格大于等于20和小于50000的行
        df = df[(df['Price'] >= 20) & (df['Price'] < 50000)]
        # 将 IsPostFree 列中的 '/' 替换成 '不包邮'
        df['IsPostFree'] = df['IsPostFree'].replace('/', '不包邮')
        # 处理 'Deal' 列
        def parse_deal(deal_str):
            if isinstance(deal_str, str):
                deal_str = deal_str.replace('人付款', '').replace('万', 'e4').replace('+', '')
                try:
                    return float(deal_str)
                except ValueError:
                    return None
            elif pd.isna(deal_str):
                return None
            else:
                return deal_str

        df['Deal'] = df['Deal'].apply(parse_deal)

        # 将 'Deal' 列中多少人看过的数据全部转换成 0
        df.loc[df['Deal'].astype(str).str.contains('人看过'), 'Deal'] = 0

        # 确保 Price 列是数值型
        df['Price'] = pd.to_numeric(df['Price'], errors='coerce')

        # 再次去除缺失值
        df = df.dropna(subset=['Price', 'Deal'])

        # 处理标题中的URL，保留有效部分
        def shorten_url(url):
            if isinstance(url, str):
                # 正则提取有效的 URL 域名部分（只保留https://开头的域名）
                match = re.search(r'https?://(?:www\.)?([^/]+)', url)
                if match:
                    return match.group(0)  # 返回有效的 URL 部分
                return url  # 如果没有匹配到，返回原始 URL
            return url

        # 假设需要处理 `Title_URL` 列中的 URL
        df['Title_URL'] = df['Title_URL'].apply(shorten_url)
        df['Shop_URL'] = df['Shop_URL'].apply(shorten_url)
        df['Img_URL'] = df['Img_URL'].apply(shorten_url)

        # 处理长 URL 进行换行展示
        def break_long_url(url):
            if isinstance(url, str):
                # 将长 URL 按 30 个字符分段，并在每段之间插入 <br>
                return '<br>'.join([url[i:i+30] for i in range(0, len(url), 30)])
            return url

        df['Title_URL'] = df['Title_URL'].apply(break_long_url)
        df['Shop_URL'] = df['Shop_URL'].apply(break_long_url)
        df['Img_URL'] = df['Img_URL'].apply(break_long_url)

        return df

    try:
        if request.method == 'POST' and request.FILES.get('file'):
            file = request.FILES['file']
            file_name = file.name
            file_path = os.path.join(settings.MEDIA_ROOT, file_name)

            # 保存文件到本地
            with open(file_path, 'wb') as f:
                for chunk in file.chunks():
                    f.write(chunk)

            # 执行数据清洗
            cleaned_df = clean_data(file_path)

            # 将数据转换为 HTML 表格
            cleaned_data_html = pd.DataFrame(cleaned_df).to_html(classes='table table-bordered table-striped', escape=False, index=False)

            return render(request, 'data-cleaning.html', {
                'cleaned_data_html': cleaned_data_html
            })
        return render(request, 'data-cleaning.html')
    except Exception as e:
        error_message = f"数据清洗过程中发生了错误：{str(e)}"
        return render(request, 'data-cleaning.html', {'error_message': error_message})