from django.urls import path

from . import views

app_name = 'articles'

urlpatterns = [
    # 文章归档列表页
    path('archive/', views.archive_list, name='archive_list'),
    # 文章详情页（通过序号访问，如 /articles/1/）
    path('<int:sequence>/', views.article_detail, name='detail'),
]