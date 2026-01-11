from django.urls import path
from . import views

urlpatterns = [
    # Главная страница
    path('', views.index, name='index'),

    # Страница со списком алгоритмов
    path('algorithms/', views.algorithms_list, name='algorithms_list'),

    # Страницы алгоритмов
    path('algorithm/<str:algorithm_name>/', views.algorithm_template, name='algorithm_page'),

    # API для алгоритмов
    path('api/run-algorithm/', views.api_run_algorithm, name='api_run_algorithm'),
    path('api/convert-graph/', views.api_convert_graph_format, name='api_convert_graph'),
    path('api/example/<str:algorithm_name>/', views.get_example_data, name='get_example_data'),

    # Построитель графов
    path('graph-builder/', views.graph_builder, name='graph_builder'),

    # Конкретные алгоритмы (старые пути для совместимости)
    path('dfs/', views.dfs_page, name='dfs_page'),
    path('kruskal/', views.kruskal_page, name='kruskal_page'),
    path('bellman/', views.bellman_page, name='bellman_page'),
    path('maxflow/', views.maxflow_page, name='maxflow_page'),
    path('scc/', views.scc_page, name='scc_page'),

    # API для конкретных алгоритмов
    path('api/dfs/', views.dfs_algorithm, name='dfs_algorithm'),
    path('api/kruskal/', views.kruskal_algorithm, name='kruskal_algorithm'),
    path('api/bellman/', views.bellman_algorithm, name='bellman_algorithm'),
    path('api/maxflow/', views.maxflow_algorithm, name='maxflow_algorithm'),
    path('api/scc/', views.scc_algorithm, name='scc_algorithm'),
]