"""
URL configuration for taobaoProject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from myapp.views import login,model,home,scrape,analysis
from django.conf import settings
from django.conf.urls.static import static



urlpatterns = [
    # path('admin/', admin.site.urls),
    #登录注册退出
    path('register/', login.register, name='register'),
    path('login/', login.user_login, name='login'),
    path('logout/', login.logout_view, name='logout'),

    #首页
    path('home/', home.home, name='home'),
    path('import/', home.import_data, name='import_data'),
    path('export/', home.export_data, name='export_data'),
    path('data-display/', home.data_display, name='data_display'),#数据展示

    #爬虫
    path('crawler_code_display/', scrape.crawler_code_display, name='crawler_code_display'),#爬虫代码展示
    path('scrape/', scrape.start_scraping, name='start_scraping'),#爬取数据
    path('data-cleaning/', scrape.data_cleaning, name='data_cleaning'),#数据清洗

    #数据分析
    path('price-analysis/', analysis.price_analysis, name='price_analysis'),
    path('price-analysis-chart/', analysis.price_chart, name='price_chart'),
    path('location-analysis/', analysis.location_analysis, name='location_analysis'),
    path('location-chart/', analysis.location_chart, name='location_chart'),
    path('price-sales-analysis/', analysis.price_sales_correlation, name='price_sales_correlation'),
    path('price-sales-plots/', analysis.price_sales_plots, name='price_sales_plots'),
    path('store-sales-analysis/', analysis.store_sales_analysis, name='store_sales_analysis'),
    path('store-sales-plot/', analysis.store_sales_plot, name='store_sales_plot'),
    path('keyword-sales-analysis/', analysis.keyword_sales_analysis, name='keyword_sales_analysis'),
    path('keyword-sales-charts/', analysis.keyword_sales_charts, name='keyword_sales_charts'),
    path('shipping-sales-analysis/', analysis.shipping_sales_analysis, name='shipping_sales_analysis'),
    path('shipping-sales-charts/', analysis.shipping_sales_charts, name='shipping_sales_charts'),

    #数据模型
    path('model_code_display/',model.model_code_display, name='model_code_display'),
    path('model_visualization/',model.model_visualize, name='model_visualize'),
    path('model_prediction/', model.predict_category, name='model_prediction')

]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
