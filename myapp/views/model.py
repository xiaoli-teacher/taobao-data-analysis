import os
import random
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from django.views.decorators.csrf import csrf_protect
from sklearn.metrics import classification_report, confusion_matrix
from django.shortcuts import render
from django.http import JsonResponse
# 读取训练好的模型和工具
import joblib
from sklearn.preprocessing import LabelEncoder

from taobaoProject import settings

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(settings.MEDIA_ROOT, 'product_classifier.pkl')
TFIDF_PATH = os.path.join(settings.MEDIA_ROOT, 'tfidf_vectorizer.pkl')
ENCODER_PATH = os.path.join(settings.MEDIA_ROOT, 'label_encoders.pkl')

model = joblib.load(MODEL_PATH)
tfidf = joblib.load(TFIDF_PATH)
label_encoders = joblib.load(ENCODER_PATH)

# 在视图函数 model_visualize 中，分析分类报告并生成结论
def model_visualize(request):
    # 获取文件路径：拼接 media 文件夹下的路径
    file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')
    data = pd.read_excel(file_path)
    data.fillna('', inplace=True)

    # 处理 Location 列：只取第一个值（省份）
    data['Province'] = data['Location'].str.split(' ').str[0]
    categorical_cols = ['Province', 'Style_1', 'Style_2', 'Style_3']

    # 编码非数值列
    label_encoders = {}
    for col in categorical_cols:
        le = LabelEncoder()
        data[col] = le.fit_transform(data[col].astype(str))
        label_encoders[col] = le

    # 文本特征提取 (TF-IDF)
    title_features = tfidf.transform(data['title']).toarray()

    # 数值特征拼接
    numerical_features = data[['Price', 'Deal', 'Province', 'Style_1', 'Style_2', 'Style_3']].values
    X = pd.concat([pd.DataFrame(title_features), pd.DataFrame(numerical_features)], axis=1)
    y = data['category']

    # 预测
    y_pred = model.predict(X)

    # 确保 charts 目录存在（存储在 media/charts 文件夹中）
    charts_dir = os.path.join(settings.MEDIA_ROOT, 'charts')
    os.makedirs(charts_dir, exist_ok=True)

    # 1. 生成分类报告热力图
    classification_report_path = os.path.join(charts_dir, 'classification_report.png')
    report = classification_report(y, y_pred, output_dict=True)
    report_df = pd.DataFrame(report).transpose()
    metrics = report_df[['precision', 'recall', 'f1-score']].iloc[:-1]

    plt.figure(figsize=(10, 6))
    sns.heatmap(metrics, annot=True, fmt=".2f", cmap="YlGnBu", cbar=True)
    plt.title("Classification Report Heatmap")
    plt.ylabel("Categories")
    plt.xlabel("Metrics")
    plt.tight_layout()
    plt.savefig(classification_report_path)
    plt.close()

    # 2. 生成混淆矩阵热力图
    confusion_matrix_path = os.path.join(charts_dir, 'confusion_matrix.png')
    cm = confusion_matrix(y, y_pred, labels=y.unique())
    plt.figure(figsize=(12, 8))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=y.unique(), yticklabels=y.unique())
    plt.title("Confusion Matrix")
    plt.ylabel("True Labels")
    plt.xlabel("Predicted Labels")
    plt.tight_layout()
    plt.savefig(confusion_matrix_path)
    plt.close()

    # 生成前端需要的数据表格
    predictions = data[['title', 'Price', 'Deal', 'Province', 'Style_1', 'Style_2', 'Style_3', 'category']].copy()
    predictions['Predicted_Category'] = y_pred  # 添加预测结果

    # 每个类别随机采样 5 条记录（可根据需要调整采样数量）
    sampled_predictions = predictions.groupby('category').apply(lambda x: x.sample(n=5, replace=True)).reset_index(drop=True)

    # 生成结论分析
    conclusion_analysis = ""

    # 分析分类报告
    avg_precision = report_df['precision'].mean()
    avg_recall = report_df['recall'].mean()
    avg_f1_score = report_df['f1-score'].mean()

    conclusion_analysis += f"<h5>结论分析</h5>"
    conclusion_analysis += f"<p><strong>整体模型性能：</strong></p>"
    conclusion_analysis += f"<ul>"
    conclusion_analysis += f"<li><strong>Precision (准确率):</strong> 模型的平均准确率为 {avg_precision:.2f}，说明模型对于分类任务的正确性较高。</li>"
    conclusion_analysis += f"<li><strong>Recall (召回率):</strong> 模型的平均召回率为 {avg_recall:.2f}，表明模型能够较好地识别不同类别。</li>"
    conclusion_analysis += f"<li><strong>F1-score (F1 分数):</strong> 模型的平均 F1 分数为 {avg_f1_score:.2f}，表示模型在准确率和召回率之间取得了较好的平衡。</li>"
    conclusion_analysis += f"</ul>"

    conclusion_analysis += f"<p><strong>混淆矩阵分析：</strong></p>"
    conclusion_analysis += f"<ul>"
    conclusion_analysis += f"<li>从混淆矩阵中可以看到，某些类别的预测误差较大，可能是由于数据不平衡或某些类别样本较少。</li>"
    conclusion_analysis += f"<li>某些类别的错误率较高，可能需要进一步调整模型的参数或进行类别平衡处理。</li>"
    conclusion_analysis += f"</ul>"

    # 渲染模板
    context = {
        'classification_report_path': os.path.join('media', 'charts', 'classification_report.png'),
        'confusion_matrix_path': os.path.join('media', 'charts', 'confusion_matrix.png'),
        'predictions': sampled_predictions.to_dict('records'),  # 转成前端友好的字典格式
        'conclusion_analysis': conclusion_analysis  # 将结论分析传递到模板
    }

    return render(request, 'model-visualization.html', context)


def model_code_display(request):
    return render(request, 'model_code_display.html')

@csrf_protect
def predict_category(request):
    def load_model():
        try:
            # 加载模型
            model = joblib.load(os.path.join(settings.MEDIA_ROOT, 'product_classifier.pkl'))
            tfidf = joblib.load(os.path.join(settings.MEDIA_ROOT, 'tfidf_vectorizer.pkl'))
            label_encoders = joblib.load(os.path.join(settings.MEDIA_ROOT, 'label_encoders.pkl'))
            return model, tfidf, label_encoders
        except Exception as e:
            raise ValueError(f"加载模型失败: {str(e)}")

    def safe_transform(label_encoder, value):
        try:
            # 如果标签在已知类别中，进行转换
            return label_encoder.transform([value])[0]
        except ValueError:
            # 如果标签不在已知类别中，返回默认值
            print(f"Unknown category: {value}")
            return -1  # 可以返回 -1 或者其他适当的默认值
    if request.method == 'POST':
        # 获取输入的特征值
        price = float(request.POST['price'])
        deal = float(request.POST['deal'])
        title = request.POST['title']
        province = request.POST['province']
        style_1 = request.POST['style_1']
        style_2 = request.POST['style_2']
        style_3 = request.POST['style_3']

        # 加载训练好的模型
        model, tfidf, label_encoders = load_model()

        # 将输入的特征转换为与训练时相同的格式
        title_features = tfidf.transform([title]).toarray()

        # 编码类别特征（与训练时一致）
        province_encoded = safe_transform(label_encoders['Province'], province)
        style_1_encoded = safe_transform(label_encoders['Style_1'], style_1)
        style_2_encoded = safe_transform(label_encoders['Style_2'], style_2)
        style_3_encoded = safe_transform(label_encoders['Style_3'], style_3)

        # 构建特征矩阵（假设使用了 Price, Deal, Province 和 Style 特征）
        features = pd.DataFrame([[price, deal, province_encoded, style_1_encoded, style_2_encoded, style_3_encoded]],
                                columns=['Price', 'Deal', 'Province', 'Style_1', 'Style_2', 'Style_3'])

        # 拼接文本特征和数值特征
        X = pd.concat([pd.DataFrame(title_features), features], axis=1)

        # 确保列名是字符串类型并移除列名
        X_no_columns = X.values  # 移除列名

        # 使用模型进行预测
        try:
            prediction = model.predict(X_no_columns)
            prediction_value = prediction[0]  # 获取单一预测结果

            # 如果 label_encoders 包含 'category'，进行反向转换
            if 'category' in label_encoders:
                predicted_category = label_encoders['category'].inverse_transform([prediction_value])[0]
            else:
                # 如果 'category' 不存在，打印出预测结果
                predicted_category = prediction_value
                print("Category encoding not found. Using raw prediction value.")

            print("Predicted Category:", predicted_category)

        except Exception as e:
            print("Error during prediction:", e)
            return render(request, 'model-prediction.html', {'error': str(e)})

        # 返回预测结果
        return render(request, 'model-prediction.html', {'prediction': predicted_category})

    return render(request, 'model-prediction.html')


