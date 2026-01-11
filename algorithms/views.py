from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import json
import sys
from io import StringIO
from typing import Dict, List, Tuple, Set, Optional, Union, Any


# Вспомогательные функции
def parse_graph_data(data):
    """Парсинг данных графа из JSON"""
    try:
        if isinstance(data, str):
            data = json.loads(data)

        # Определяем формат входных данных
        if 'edges' in data and 'vertices' in data:
            # Новый формат (для алгоритмов)
            edges = data['edges']
            vertices = data['vertices']

            # Преобразуем формат для алгоритмов
            if edges and len(edges[0]) == 2:
                # Формат для SCC: [[from, to], ...]
                formatted_edges = edges
            elif edges and len(edges[0]) == 3:
                # Формат с весом: [[from, to, weight], ...]
                formatted_edges = edges
            else:
                raise ValueError("Неверный формат ребер")

            return {
                'edges': formatted_edges,
                'vertices': vertices
            }

        elif 'nodes' in data and 'edges' in data:
            # Старый формат из построителя графов
            nodes = data['nodes']
            edges = data['edges']
            directed = data.get('directed', True)

            # Извлекаем вершины
            vertices = [node['id'] for node in nodes]

            # Преобразуем ребра в новый формат
            formatted_edges = []
            for edge in edges:
                if isinstance(edge, dict):
                    # Формат: {"from": x, "to": y, "weight": w}
                    formatted_edges.append([
                        edge['from'],
                        edge['to'],
                        edge.get('weight', 1)
                    ])
                elif isinstance(edge, list) and len(edge) == 2:
                    # Формат: [from, to]
                    formatted_edges.append(edge)

            return {
                'edges': formatted_edges,
                'vertices': vertices,
                'directed': directed
            }
        else:
            raise ValueError("Неверный формат данных графа")

    except Exception as e:
        raise ValueError(f"Ошибка парсинга данных графа: {str(e)}")


def convert_to_adjacency_list(edges, vertices, directed=True):
    """Преобразование списка ребер в список смежности"""
    adj = {vertex: [] for vertex in vertices}

    for edge in edges:
        if len(edge) == 2:
            u, v = edge
            weight = 1
        elif len(edge) == 3:
            u, v, weight = edge
        else:
            continue

        if directed:
            if u in adj:
                adj[u].append((v, weight))
            else:
                adj[u] = [(v, weight)]
        else:
            # Для неориентированного графа добавляем в обе стороны
            if u in adj:
                adj[u].append((v, weight))
            else:
                adj[u] = [(v, weight)]

            if v in adj:
                adj[v].append((u, weight))
            else:
                adj[v] = [(u, weight)]

    return adj


# Главная страница
def index(request):
    return render(request, 'algorithms/index.html')


# Страница построителя графов
def graph_builder(request):
    return render(request, 'algorithms/graph_builder.html')


# ==================== Поиск в глубину (DFS) ====================
def dfs_page(request):
    context = {
        'title': 'Поиск в глубину (DFS)',
        'header': '🔍 Поиск в глубину (DFS)',
        'description': 'Алгоритм поиска в глубину с классификацией дуг'
    }
    return render(request, 'algorithms/algorithm_template.html', context)


def create_builder_format_graph_from_tree(dfs_result, directed=True):
    """Создает граф в формате построителя из дерева DFS"""
    import math

    # Получаем все вершины из дерева
    vertices = list(dfs_result.get('num', {}).keys())
    if not vertices:
        return None

    # Получаем древесные ребра
    tree_edges = dfs_result.get('arcs', {}).get('tree', [])

    # Генерируем координаты для вершин (распределяем по дереву)
    center_x = 400
    center_y = 300
    radius = 200

    nodes = []
    for i, vertex in enumerate(vertices):
        angle = (i / len(vertices)) * 2 * math.pi
        x = int(center_x + radius * math.cos(angle))
        y = int(center_y + radius * math.sin(angle))

        nodes.append({
            "id": str(vertex),
            "label": str(vertex),
            "x": x,
            "y": y
        })

    # Создаем рёбра из дерева DFS
    builder_edges = []
    adjacency = {str(v): [] for v in vertices}
    edge_id = 1

    # Добавляем древесные рёбра
    for from_vertex, to_vertex in tree_edges:
        from_str = str(from_vertex)
        to_str = str(to_vertex)

        # Добавляем ребро
        builder_edges.append({
            "id": edge_id,
            "from": from_str,
            "to": to_str,
            "weight": 1  # Вес по умолчанию
        })
        edge_id += 1

        # Добавляем в adjacency
        adjacency[from_str].append({
            "node": to_str,
            "weight": 1
        })

        # Если граф неориентированный, добавляем обратное ребро
        if not directed:
            builder_edges.append({
                "id": edge_id,
                "from": to_str,
                "to": from_str,
                "weight": 1
            })
            edge_id += 1

            adjacency[to_str].append({
                "node": from_str,
                "weight": 1
            })

    # Создаем финальный граф
    graph = {
        "nodes": nodes,
        "edges": builder_edges,
        "directed": directed,
        "adjacency": adjacency,
        "metadata": {
            "algorithm": "dfs",
            "dfs_order": dfs_result.get('dfs_order', []),
            "components": dfs_result.get('components', []),
            "has_cycles": dfs_result.get('has_cycles', False)
        }
    }

    return graph


@csrf_exempt
@require_POST
def dfs_algorithm(request):
    try:
        data = json.loads(request.body)
        graph_data = parse_graph_data(data)

        # Извлекаем дополнительные параметры
        directed = data.get('directed', True)
        start_vertex = data.get('start_vertex')

        # Преобразуем в список смежности
        adj_list = convert_to_adjacency_list(
            graph_data['edges'],
            graph_data['vertices'],
            directed
        )

        # Для DFS нужен список смежности без весов
        dfs_adj_list = {}
        for vertex, neighbors in adj_list.items():
            dfs_adj_list[vertex] = [n[0] for n in neighbors]

        # Запускаем DFS алгоритм
        from .alghorithms import perform_dfs
        result = perform_dfs(dfs_adj_list, directed, start_vertex)

        # Создаем граф в формате построителя ИЗ ДЕРЕВА DFS
        export_graph = create_builder_format_graph_from_tree(
            dfs_result=result,
            directed=directed
        )

        # Добавляем граф в формате построителя
        result['builder_graph'] = export_graph

        return JsonResponse({
            'success': True,
            'result': result
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


# ==================== Алгоритм Краскала ====================
def kruskal_page(request):
    context = {
        'title': 'Алгоритм Краскала',
        'header': '🌳 Алгоритм Краскала',
        'description': 'Алгоритм построения минимального остовного дерева'
    }
    return render(request, 'algorithms/algorithm_template.html', context)


@csrf_exempt
@require_POST
def kruskal_algorithm(request):
    try:
        data = json.loads(request.body)
        graph_data = parse_graph_data(data)

        # Для Краскала нужны ребра с весом
        edges = []
        for edge in graph_data['edges']:
            if len(edge) == 3:
                edges.append(edge)
            elif len(edge) == 2:
                # Добавляем вес по умолчанию
                edges.append([edge[0], edge[1], 1])

        # Запускаем алгоритм Краскала
        from .alghorithms import kruskal_mst
        result = kruskal_mst(edges, graph_data['vertices'])

        # Добавляем полную информацию о графе для экспорта
        result['full_graph'] = {
            'vertices': graph_data['vertices'],
            'edges': edges,
            'directed': False
        }

        # Добавляем информацию для визуализации
        result['visualization'] = {
            'nodes': graph_data['vertices'],
            'edges': edges,
            'mst_edges': result['mst_edges']
        }

        return JsonResponse({
            'success': True,
            'result': result
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


# ==================== Алгоритм Форда-Беллмана ====================
def bellman_page(request):
    context = {
        'title': 'Алгоритм Форда-Беллмана',
        'header': '🔗 Алгоритм Форда-Беллмана',
        'description': 'Алгоритм поиска кратчайших путей в графе с отрицательными весами'
    }
    return render(request, 'algorithms/algorithm_template.html', context)


@csrf_exempt
@require_POST
def bellman_algorithm(request):
    try:
        data = json.loads(request.body)
        graph_data = parse_graph_data(data)

        # Извлекаем стартовую вершину
        start_vertex = data.get('start_vertex')
        if not start_vertex:
            # Берем первую вершину по умолчанию
            start_vertex = graph_data['vertices'][0]

        # Для Беллмана нужны ребра с весом
        edges = []
        for edge in graph_data['edges']:
            if len(edge) == 3:
                edges.append(edge)
            elif len(edge) == 2:
                # Добавляем вес по умолчанию
                edges.append([edge[0], edge[1], 1])

        # Запускаем алгоритм Форда-Беллмана
        from .ford_belman import ford_bellman, generate_final_result_graph
        result = ford_bellman(edges, start_vertex, graph_data['vertices'])
        final_res = generate_final_result_graph()
        print(final_res)
        # Добавляем информацию для визуализации
        result['visualization'] = {
            'nodes': graph_data['vertices'],
            'edges': edges,
            'start_vertex': start_vertex,
            'distances': result['distances'],
            'predecessors': result['predecessors']
        }
        result['final'] = {'result': final_res}

        return JsonResponse({
            'success': True,
            'result': result
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


# ==================== Максимальный поток ====================
def maxflow_page(request):
    context = {
        'title': 'Максимальный поток',
        'header': '💧 Алгоритм максимального потока',
        'description': 'Алгоритм проталкивания предпотока для нахождения максимального потока'
    }
    return render(request, 'algorithms/algorithm_template.html', context)


@csrf_exempt
@require_POST
def maxflow_algorithm(request):
    try:
        data = json.loads(request.body)
        graph_data = parse_graph_data(data)

        # Извлекаем исток и сток
        source = data.get('source', 0)
        sink = data.get('sink', len(graph_data['vertices']) - 1)

        # Для максимального потока нужны ребра с пропускной способностью
        edges = []
        for edge in graph_data['edges']:
            if len(edge) == 3:
                edges.append(edge)
            elif len(edge) == 2:
                # Добавляем пропускную способность по умолчанию
                edges.append([edge[0], edge[1], 1])

        # Определяем количество вершин
        vertices = graph_data['vertices']
        if not all(isinstance(v, int) for v in vertices):
            # Преобразуем вершины в числовой формат
            vertex_map = {}
            for i, v in enumerate(vertices):
                vertex_map[v] = i

            # Переиндексируем ребра
            reindexed_edges = []
            for edge in edges:
                u, v, cap = edge
                reindexed_edges.append([vertex_map[u], vertex_map[v], cap])
            edges = reindexed_edges
            vertices = list(range(len(vertices)))
            source = vertex_map.get(source, source)
            sink = vertex_map.get(sink, sink)

        # Создаем объект алгоритма PushRelabel
        from .PushRelabelMaxFlow import PushRelabel
        n = len(vertices)
        pr = PushRelabel(n)

        # Добавляем ребра
        for edge in edges:
            u, v, cap = edge
            pr.add_edge(u, v, cap)

        # Находим максимальный поток
        max_flow = pr.max_flow(source, sink)

        # Получаем структурированные результаты
        result = pr.get_result(source, sink)

        # Добавляем исходные данные для визуализации
        result['input'] = {
            'vertices': vertices,
            'edges': edges,
            'source': source,
            'sink': sink
        }

        return JsonResponse({
            'success': True,
            'result': result
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


# ==================== Компоненты сильной связности ====================
def scc_page(request):
    context = {
        'title': 'Компоненты сильной связности',
        'header': '🔗 Компоненты сильной связности (SCC)',
        'description': 'Алгоритм Косарайю для нахождения сильно связных компонент'
    }
    return render(request, 'algorithms/algorithm_template.html', context)


@csrf_exempt
@require_POST
def scc_algorithm(request):
    try:
        data = json.loads(request.body)
        graph_data = parse_graph_data(data)

        # Для SCC нужны просто ребра без весов
        edges = []
        for edge in graph_data['edges']:
            if len(edge) == 2:
                edges.append(edge)
            elif len(edge) == 3:
                # Берем только вершины, игнорируем вес
                edges.append([edge[0], edge[1]])

        # Создаем объект алгоритма
        n = len(graph_data['vertices'])

        # Проверяем, что вершины нумеруются с 1
        vertices = graph_data['vertices']
        if not all(isinstance(v, int) for v in vertices):
            # Преобразуем вершины в числовой формат (1-indexed)
            vertex_map = {}
            for i, v in enumerate(vertices, 1):
                vertex_map[v] = i

            # Переиндексируем ребра (1-indexed)
            reindexed_edges = []
            for edge in edges:
                u, v = edge
                reindexed_edges.append([vertex_map[u], vertex_map[v]])
            edges = reindexed_edges
            vertices = list(range(1, len(vertices) + 1))

        # Создаем объект SCC (1-indexed)
        from .alghorithms import StronglyConnectedComponents
        scc = StronglyConnectedComponents(len(vertices))

        # Добавляем ребра
        for edge in edges:
            u, v = edge
            scc.add_edge(u, v)

        # Находим компоненты
        result = scc.find_components()

        # Преобразуем результат
        result_dict = {
            'count': result['count'],
            'components': result['components'],
            'vertex_component': result['vertex_component']
        }

        # Получаем граф конденсации
        cond_graph, comp_sizes = scc.get_condensation_graph()
        result_dict['condensation_graph'] = cond_graph
        result_dict['component_sizes'] = comp_sizes

        # Добавляем информацию для визуализации
        result_dict['visualization'] = {
            'nodes': vertices,
            'edges': edges,
            'components': result['components']
        }

        return JsonResponse({
            'success': True,
            'result': result_dict
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


# ==================== Шаблон для алгоритмов ====================
def algorithm_template(request, algorithm_name):
    """Общий шаблон для всех алгоритмов"""

    algorithm_pages = {
        'dfs': {
            'title': 'Поиск в глубину (DFS)',
            'header': '🔍 Поиск в глубину (DFS)',
            'description': 'Алгоритм поиска в глубину с классификацией дуг'
        },
        'kruskal': {
            'title': 'Алгоритм Краскала',
            'header': '🌳 Алгоритм Краскала',
            'description': 'Алгоритм построения минимального остовного дерева'
        },
        'bellman': {
            'title': 'Алгоритм Форда-Беллмана',
            'header': '🔗 Алгоритм Форда-Беллмана',
            'description': 'Алгоритм поиска кратчайших путей в графе с отрицательными весами'
        },
        'maxflow': {
            'title': 'Максимальный поток',
            'header': '💧 Алгоритм максимального потока',
            'description': 'Алгоритм проталкивания предпотока для нахождения максимального потока'
        },
        'scc': {
            'title': 'Компоненты сильной связности',
            'header': '🔗 Компоненты сильной связности (SCC)',
            'description': 'Алгоритм Косарайю для нахождения сильно связных компонент'
        }
    }

    if algorithm_name not in algorithm_pages:
        return render(request, 'algorithms/404.html')

    context = algorithm_pages[algorithm_name]
    context['algorithm_name'] = algorithm_name

    return render(request, 'algorithms/algorithm_template.html', context)


# ==================== Страница со всеми алгоритмами ====================
def algorithms_list(request):
    """Страница со списком всех алгоритмов"""

    algorithms = [
        {
            'name': 'dfs',
            'title': 'Поиск в глубину (DFS)',
            'description': 'Алгоритм поиска в глубину с классификацией дуг',
            'icon': '🔍',
            'color': 'blue'
        },
        {
            'name': 'kruskal',
            'title': 'Алгоритм Краскала',
            'description': 'Построение минимального остовного дерева',
            'icon': '🌳',
            'color': 'green'
        },
        {
            'name': 'bellman',
            'title': 'Алгоритм Форда-Беллмана',
            'description': 'Кратчайшие пути с отрицательными весами',
            'icon': '🔗',
            'color': 'purple'
        },
        {
            'name': 'maxflow',
            'title': 'Максимальный поток',
            'description': 'Алгоритм проталкивания предпотока',
            'icon': '💧',
            'color': 'teal'
        },
        {
            'name': 'scc',
            'title': 'Компоненты сильной связности',
            'description': 'Алгоритм Косарайю для SCC',
            'icon': '🔗',
            'color': 'orange'
        }
    ]

    return render(request, 'algorithms_list.html', {
        'algorithms': algorithms
    })


# ==================== API для тестирования ====================
@csrf_exempt
@require_POST
def api_run_algorithm(request):
    """Универсальный API для запуска любого алгоритма"""
    try:
        data = json.loads(request.body)

        algorithm = data.get('algorithm')
        if not algorithm:
            return JsonResponse({
                'success': False,
                'error': 'Не указан алгоритм'
            }, status=400)

        # Маршрутизация по алгоритмам
        if algorithm == 'dfs':
            return dfs_algorithm(request)
        elif algorithm == 'kruskal':
            return kruskal_algorithm(request)
        elif algorithm == 'bellman':
            return bellman_algorithm(request)
        elif algorithm == 'maxflow':
            return maxflow_algorithm(request)
        elif algorithm == 'scc':
            return scc_algorithm(request)
        else:
            return JsonResponse({
                'success': False,
                'error': f'Алгоритм "{algorithm}" не найден'
            }, status=400)

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


# ==================== Вспомогательные API ====================
@csrf_exempt
def api_convert_graph_format(request):
    """API для конвертации формата графа"""
    try:
        data = json.loads(request.body)
        graph_data = parse_graph_data(data)

        target_format = data.get('format', 'algorithm')

        if target_format == 'algorithm':
            # Преобразуем в формат для алгоритмов
            result = {
                'edges': graph_data['edges'],
                'vertices': graph_data['vertices']
            }
        else:
            # Оставляем как есть
            result = graph_data

        return JsonResponse({
            'success': True,
            'result': result
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


# ==================== Примеры данных ====================
def get_example_data(request, algorithm_name):
    """Возвращает пример данных для алгоритма"""

    examples = {
        'dfs': {
            'edges': [
                [1, 2], [1, 6],
                [2, 3], [2, 4], [2, 5],
                [3, 1], [3, 5],
                [4, 5],
                [5, 4],
                [6, 7],
                [7, 6]
            ],
            'vertices': [1, 2, 3, 4, 5, 6, 7],
            'directed': True
        },
        'kruskal': {
            'edges': [
                [1, 2, 2], [1, 4, 4],
                [2, 4, 1], [3, 5, 5],
                [3, 6, 3], [5, 6, 4],
                [2, 3, 7], [2, 5, 2],
                [4, 5, 6], [4, 7, 8]
            ],
            'vertices': [1, 2, 3, 4, 5, 6, 7]
        },
        'bellman': {
            'edges': [
                [1, 2, 6], [1, 3, 7],
                [1, 4, 8], [2, 3, -1],
                [2, 5, 5], [3, 4, -4],
                [3, 5, 9], [4, 2, 2],
                [4, 5, -3], [5, 1, 7],
                [5, 3, -6]
            ],
            'vertices': [1, 2, 3, 4, 5],
            'start_vertex': 1
        },
        'maxflow': {
            'edges': [
                [0, 1, 16], [0, 2, 13],
                [1, 2, 10], [1, 3, 12],
                [2, 1, 4], [2, 4, 14],
                [3, 2, 9], [3, 5, 20],
                [4, 3, 7], [4, 5, 4]
            ],
            'vertices': [0, 1, 2, 3, 4, 5],
            'source': 0,
            'sink': 5
        },
        'scc': {
            'edges': [
                [1, 2], [2, 3],
                [3, 1], [3, 4],
                [4, 5], [5, 6],
                [6, 4], [6, 7],
                [7, 8], [8, 9],
                [9, 7]
            ],
            'vertices': [1, 2, 3, 4, 5, 6, 7, 8, 9]
        }
    }

    if algorithm_name not in examples:
        return JsonResponse({
            'success': False,
            'error': 'Пример для этого алгоритма не найден'
        }, status=404)

    return JsonResponse({
        'success': True,
        'example': examples[algorithm_name]
    })