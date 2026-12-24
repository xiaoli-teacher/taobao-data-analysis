import os
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import logging

from taobaoProject import settings

# 设置日志
logging.basicConfig(level=logging.INFO)

# 读取数据
file_path = os.path.join(settings.MEDIA_ROOT, '淘宝电子产品信息.xlsx')
data = pd.read_excel(file_path)

# 数据预处理
logging.info("开始数据预处理")

# 填充缺失值
data.fillna({
    'Price': data['Price'].mean(),
    'Deal': data['Deal'].mean(),
    'Style_1': data['Style_1'].mode()[0],
    'Style_2': data['Style_2'].mode()[0],
    'Style_3': data['Style_3'].mode()[0],
}, inplace=True)

# 处理 Location 列：提取省份
data['Province'] = data['Location'].str.split(' ').str[0]

# 转换分类变量为数值
label_encoders = {}
categorical_cols = ['Province', 'Style_1', 'Style_2', 'Style_3']
for col in categorical_cols:
    le = LabelEncoder()
    data[col] = le.fit_transform(data[col].astype(str))
    label_encoders[col] = le

# 保存 label_encoders
joblib.dump(label_encoders, os.path.join(settings.MEDIA_ROOT, 'label_encoders.pkl'))


# 文本特征提取 (TF-IDF)
tfidf = TfidfVectorizer(max_features=1000, min_df=5, max_df=0.9)
title_features = tfidf.fit_transform(data['title']).toarray()

# 拼接数值特征
numerical_features = data[['Price', 'Deal', 'Province', 'Style_1', 'Style_2', 'Style_3']].values
X = pd.concat([pd.DataFrame(title_features), pd.DataFrame(numerical_features)], axis=1)
y = data['category']

# 数据集划分
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 模型训练
logging.info("开始训练模型")
model = RandomForestClassifier(n_estimators=100, random_state=42)

# 交叉验证评估模型
cross_val_scores = cross_val_score(model, X, y, cv=5)
logging.info(f"交叉验证得分: {cross_val_scores}")
logging.info(f"交叉验证平均得分: {cross_val_scores.mean()}")

# 超参数调优（可选）
param_grid = {
    'n_estimators': [100, 200],
    'max_depth': [10, 20, None],
    'min_samples_split': [2, 5, 10]
}
grid_search = GridSearchCV(model, param_grid, cv=3)
grid_search.fit(X_train, y_train)
logging.info(f"最佳参数: {grid_search.best_params_}")

# 使用最佳参数训练模型
model = grid_search.best_estimator_

model.fit(X_train, y_train)

# 模型评估
y_pred = model.predict(X_test)
logging.info("模型评估结果:")
logging.info(classification_report(y_test, y_pred))



# 保存模型
joblib.dump(model, os.path.join(settings.MEDIA_ROOT, 'product_classifier.pkl'))
joblib.dump(tfidf, os.path.join(settings.MEDIA_ROOT, 'tfidf_vectorizer.pkl'))

logging.info("模型训练完成，模型已保存")

