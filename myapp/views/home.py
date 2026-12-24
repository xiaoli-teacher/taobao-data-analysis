import io
import os
from pathlib import Path


import pandas as pd
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponse
from django.shortcuts import redirect, render

from taobaoProject import settings


#首页
def home(request):
    return render(request, 'home.html')
EXCEL_FOLDER = 'media/'  # Excel 文件存储的文件夹路径
# 处理数据展示视图
def data_display(request):
    # 获取media文件夹的路径
    media_dir = Path(settings.MEDIA_ROOT)
    # 获取所有.xlsx文件
    files = [f for f in os.listdir(media_dir) if f.endswith('.xlsx')]
    # 默认选择第一个文件
    selected_file = files[0] if files else None
    search_term = request.GET.get('search', '').strip()  # 获取搜索词

    if selected_file:
        try:
            # 读取选中的文件
            file_path = media_dir / selected_file
            df = pd.read_excel(file_path)

            # 如果有搜索词，进行过滤
            if search_term:
                # 进行模糊匹配，匹配所有列
                mask = df.apply(lambda row: row.astype(str).str.contains(search_term, case=False).any(), axis=1)
                df = df[mask]

            # 处理分页
            paginator = Paginator(df.values.tolist(), 10)  # 每页10行数据
            page_number = request.GET.get('page', 1)  # 获取当前页码，默认第一页
            page_obj = paginator.get_page(page_number)

            return render(request, 'data-display.html', {
                'files': files,
                'selected_file': selected_file,
                'page_obj': page_obj,
                'search_term': search_term  # 将搜索词传递给前端
            })
        except Exception as e:
            return render(request, 'data-display.html', {
                'files': files,
                'selected_file': selected_file,
                'error_message': f"读取文件时出错: {str(e)}"
            })
    else:
        return render(request, 'data-display.html', {
            'error_message': '没有可供选择的文件'
        })

#获取文件列表
def get_files():
    media_dir = settings.MEDIA_ROOT
    return [f for f in os.listdir(media_dir) if f.endswith(('.csv', '.xlsx', '.json'))]
#导入
def import_data(request):
    if request.method == 'POST' and request.FILES.get('file'):
        file = request.FILES['file']
        # 保存文件到 media 目录
        file_path = Path(settings.MEDIA_ROOT) / file.name
        with open(file_path, 'wb') as f:
            for chunk in file.chunks():
                f.write(chunk)
    return redirect('data_display')  # 导入完成后跳转到数据展示页面
# 导出
def export_data(request):
    # 获取文件路径，确保 URL 参数正确传递
    file_name = request.GET.get('file', '').strip()

    if not file_name:
        return HttpResponse('文件名缺失', status=400)  # 如果没有文件名，返回 400 错误

    file_path = Path(settings.MEDIA_ROOT) / file_name  # 构建文件路径

    if not file_path.exists():
        return HttpResponse(f'文件 {file_name} 不存在', status=400)  # 如果文件不存在，返回 400 错误

    # 根据文件类型进行导出
    if file_name.endswith('.csv'):
        df = pd.read_csv(file_path)
        response = HttpResponse(df.to_csv(index=False), content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{file_name}"'
    elif file_name.endswith('.xlsx'):
        df = pd.read_excel(file_path)

        # 使用 BytesIO 输出 Excel 文件
        with io.BytesIO() as output:
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False)
            output.seek(0)  # 重置指针
            response = HttpResponse(output.read(),
                                    content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            response['Content-Disposition'] = f'attachment; filename="{file_name}"'
    elif file_name.endswith('.json'):
        df = pd.read_json(file_path)
        response = HttpResponse(df.to_json(orient='records').encode('utf-8'), content_type='application/json')
        response['Content-Disposition'] = f'attachment; filename="{file_name}"'
    else:
        return HttpResponse('不支持的文件格式', status=400)

    return response