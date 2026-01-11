from typing import Dict, List, Tuple, Set, Optional, Union, Any
from dataclasses import dataclass
import json


@dataclass
class Edge:
    """Класс для представления ребра графа"""
    u: Any  # вершина 1
    v: Any  # вершина 2
    weight: float  # вес ребра
    
    def __lt__(self, other: 'Edge') -> bool:
        """Сравнение для сортировки по весу"""
        return self.weight < other.weight
    
    def __repr__(self) -> str:
        return f"({self.u},{self.v}):{self.weight}"


class UnionFind:
    """Структура данных для непересекающихся множеств (DSU)"""
    
    def __init__(self, vertices: List[Any]):
        """
        Инициализация DSU
        
        Args:
            vertices: список вершин графа
        """
        self.parent: Dict[Any, Any] = {}
        self.rank: Dict[Any, int] = {}
        
        for vertex in vertices:
            self.parent[vertex] = vertex
            self.rank[vertex] = 0
    
    def find(self, x: Any) -> Any:
        """
        Нахождение представителя множества (с оптимизацией сжатия пути)
        
        Args:
            x: вершина
            
        Returns:
            представитель множества
        """
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])  # рекурсивное сжатие пути
        return self.parent[x]
    
    def union(self, x: Any, y: Any) -> bool:
        """
        Объединение двух множеств по рангу
        
        Args:
            x, y: вершины для объединения
            
        Returns:
            True если множества были объединены, False если уже в одном множестве
        """
        root_x = self.find(x)
        root_y = self.find(y)
        
        if root_x == root_y:
            return False  # уже в одном множестве
        
        # Объединение по рангу
        if self.rank[root_x] < self.rank[root_y]:
            self.parent[root_x] = root_y
        elif self.rank[root_x] > self.rank[root_y]:
            self.parent[root_y] = root_x
        else:
            self.parent[root_y] = root_x
            self.rank[root_x] += 1
        
        return True
    
    def connected(self, x: Any, y: Any) -> bool:
        """
        Проверка, находятся ли вершины в одном множестве
        
        Args:
            x, y: вершины для проверки
            
        Returns:
            True если в одном множестве, иначе False
        """
        return self.find(x) == self.find(y)
    
    def get_sets(self) -> Dict[Any, List[Any]]:
        """
        Получение всех непересекающихся множеств
        
        Returns:
            Словарь {представитель: [вершины]}
        """
        sets: Dict[Any, List[Any]] = {}
        for vertex in self.parent.keys():
            root = self.find(vertex)
            if root not in sets:
                sets[root] = []
            sets[root].append(vertex)
        return sets


class KruskalResult:
    """Класс для хранения результатов алгоритма Краскала"""
    
    def __init__(self):
        self.mst_edges: List[Edge] = []  # ребра минимального остова
        self.total_weight: float = 0.0   # общий вес остова
        self.steps: List[Dict] = []      # шаги алгоритма для визуализации
        self.forest: Dict[Any, List[Tuple[Any, float]]] = {}  # структура остова
        self.connected_components: List[List[Any]] = []  # компоненты связности
        
    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразование результатов в словарь для фронтенда
        
        Returns:
            Dict с результатами
        """
        # Преобразуем ребра в формат для JSON
        mst_edges_formatted = []
        for edge in self.mst_edges:
            mst_edges_formatted.append({
                'u': edge.u,
                'v': edge.v,
                'weight': edge.weight
            })
        
        # Форматируем структуру остова
        forest_formatted = {}
        for vertex, neighbors in self.forest.items():
            forest_formatted[str(vertex)] = [
                {'v': v, 'weight': w} for v, w in neighbors
            ]
        
        return {
            # Основные результаты
            'mst_edges': mst_edges_formatted,
            'total_weight': self.total_weight,
            'connected_components': self.connected_components,
            
            # Шаги алгоритма для анимации/визуализации
            'steps': self.steps,
            
            # Структура остова
            'forest': forest_formatted,
            
            # Статистика
            'statistics': {
                'edges_count': len(self.mst_edges),
                'vertices_count': sum(len(comp) for comp in self.connected_components),
                'components_count': len(self.connected_components),
                'average_edge_weight': self.total_weight / len(self.mst_edges) if self.mst_edges else 0
            }
        }
    
    def get_mst_as_graph(self) -> Dict[Any, List[Tuple[Any, float]]]:
        """
        Получение минимального остова в виде списков смежности
        
        Returns:
            Граф остова {вершина: [(сосед, вес), ...]}
        """
        return self.forest
    
    def get_edges_sorted_by_weight(self) -> List[Edge]:
        """
        Получение ребер остова, отсортированных по весу
        
        Returns:
            Список ребер
        """
        return sorted(self.mst_edges, key=lambda e: e.weight)


class KruskalAlgorithm:
    """Реализация алгоритма Краскала для построения минимального остова"""
    
    def __init__(self):
        self.graph: Optional[List[Edge]] = None
        self.vertices: List[Any] = []
        self.result: Optional[KruskalResult] = None
    
    def find_mst(self, 
                 edges: List[Tuple[Any, Any, float]],
                 vertices: Optional[List[Any]] = None) -> KruskalResult:
        """
        Основной метод алгоритма Краскала
        
        Args:
            edges: список ребер в формате [(u, v, weight), ...]
            vertices: список вершин (опционально, если не указан, извлекается из ребер)
            
        Returns:
            KruskalResult: объект с результатами
        """
        # Инициализация
        self.result = KruskalResult()
        
        # Преобразуем ребра в объекты Edge
        self.graph = [Edge(u, v, weight) for u, v, weight in edges]
        
        # Определяем множество вершин
        if vertices is None:
            vertex_set = set()
            for edge in self.graph:
                vertex_set.add(edge.u)
                vertex_set.add(edge.v)
            self.vertices = sorted(list(vertex_set))
        else:
            self.vertices = vertices
        
        # Сортируем ребра по весу (шаг 3 алгоритма)
        sorted_edges = sorted(self.graph)
        
        # Инициализация DSU (шаг 2 алгоритма)
        uf = UnionFind(self.vertices)
        
        # Шаг 4-7: построение минимального остова
        step_counter = 0
        for edge in sorted_edges:
            step_counter += 1
            step_info = {
                'step': step_counter,
                'edge': {'u': edge.u, 'v': edge.v, 'weight': edge.weight},
                'action': None,
                'dsu_state': {
                    'parent': uf.parent.copy(),
                    'rank': uf.rank.copy()
                },
                'current_mst': [{'u': e.u, 'v': e.v, 'weight': e.weight} 
                               for e in self.result.mst_edges]
            }
            
            # Проверяем, образуют ли вершины ребра цикл
            if uf.union(edge.u, edge.v):
                # Ребро не образует цикл - добавляем в остов
                self.result.mst_edges.append(edge)
                self.result.total_weight += edge.weight
                step_info['action'] = 'added'
            else:
                # Ребро образует цикл - пропускаем
                step_info['action'] = 'skipped'
            
            self.result.steps.append(step_info)
            
            # Если добавили n-1 ребро для связного графа, можно остановиться
            if len(self.result.mst_edges) == len(self.vertices) - 1:
                break
        
        # Построение структуры остова
        self._build_forest_structure()
        
        # Определение компонент связности
        self._find_connected_components(uf)
        
        return self.result
    
    def _build_forest_structure(self) -> None:
        """Построение структуры остова в виде списков смежности"""
        self.result.forest = {vertex: [] for vertex in self.vertices}
        
        for edge in self.result.mst_edges:
            # Добавляем в обе стороны для неориентированного графа
            self.result.forest[edge.u].append((edge.v, edge.weight))
            self.result.forest[edge.v].append((edge.u, edge.weight))
    
    def _find_connected_components(self, uf: UnionFind) -> None:
        """Нахождение компонент связности в построенном остове"""
        # Используем DSU для определения компонент
        components_dict: Dict[Any, List[Any]] = {}
        
        for vertex in self.vertices:
            root = uf.find(vertex)
            if root not in components_dict:
                components_dict[root] = []
            components_dict[root].append(vertex)
        
        self.result.connected_components = list(components_dict.values())
    
    def find_mst_from_adjacency(self, 
                                graph: Dict[Any, List[Tuple[Any, float]]]) -> KruskalResult:
        """
        Построение MST из графа, заданного списками смежности
        
        Args:
            graph: граф в виде {вершина: [(сосед, вес), ...]}
            
        Returns:
            KruskalResult: объект с результатами
        """
        # Преобразуем в список ребер
        edges_set = set()
        vertices = set()
        
        for u, neighbors in graph.items():
            vertices.add(u)
            for v, weight in neighbors:
                vertices.add(v)
                # Чтобы избежать дублирования ребер в неориентированном графе
                edge_tuple = tuple(sorted((u, v))) + (weight,)
                edges_set.add(edge_tuple)
        
        edges = [(u, v, w) for u, v, w in edges_set]
        return self.find_mst(edges, list(vertices))


# Фабричный метод для удобного использования
def kruskal_mst(edges: List[Tuple[Any, Any, float]],
                vertices: Optional[List[Any]] = None) -> Dict[str, Any]:
    """
    Выполняет алгоритм Краскала и возвращает результаты в удобном формате
    
    Args:
        edges: список ребер в формате [(u, v, weight), ...]
        vertices: список вершин (опционально)
        
    Returns:
        Dict с результатами в формате для фронтенда
    """
    kruskal = KruskalAlgorithm()
    result = kruskal.find_mst(edges, vertices)
    return result.to_dict()


# Примеры использования
if __name__ == "__main__":
    print("=" * 70)
    print("АЛГОРИТМ КРАСКАЛА - ПОСТРОЕНИЕ МИНИМАЛЬНОГО ОСТОВНОГО ДЕРЕВА")
    print("=" * 70)
    
    # Пример 1: Граф из методички (Рис. 23)
    print("\nПРИМЕР 1: ГРАФ ИЗ МЕТОДИЧКИ (РИС. 23)")
    print("-" * 50)
    
    # Ребра графа: (вершина1, вершина2, вес)
    edges_example1 = [
        (1, 2, 2), (1, 4, 4), (2, 4, 1), (3, 5, 5),
        (3, 6, 3), (5, 6, 4), (2, 3, 7), (2, 5, 2),
        (4, 5, 6), (4, 7, 8)
    ]
    
    # Вершины графа
    vertices_example1 = [1, 2, 3, 4, 5, 6, 7]
    
    # Способ 1: Использование фабричного метода
    result1 = kruskal_mst(edges_example1, vertices_example1)
    
    print("\nРезультаты (способ 1 - фабричный метод):")
    print(f"Общий вес остова: {result1['total_weight']}")
    print(f"Количество ребер в остове: {result1['statistics']['edges_count']}")
    print(f"Количество компонент связности: {result1['statistics']['components_count']}")
    
    print("\nРебра минимального остова:")
    for edge in result1['mst_edges']:
        print(f"  ({edge['u']}, {edge['v']}) вес: {edge['weight']}")
    
    print("\nСтруктура остова (списки смежности):")
    for vertex, neighbors in result1['forest'].items():
        neighbor_str = ', '.join([f"{v}({w})" for v, w in neighbors])
        print(f"  {vertex}: {neighbor_str}")
    
    # Способ 2: Использование класса напрямую с шагами алгоритма
    print("\n\nПРИМЕР 2: ПОДРОБНЫЕ ШАГИ АЛГОРИТМА")
    print("-" * 50)
    
    kruskal2 = KruskalAlgorithm()
    result_obj2 = kruskal2.find_mst(edges_example1, vertices_example1)
    
    print("\nПервые 5 шагов алгоритма:")
    for step in result_obj2.steps[:5]:
        action_str = "ДОБАВЛЕНО" if step['action'] == 'added' else "ПРОПУЩЕНО (цикл)"
        print(f"Шаг {step['step']}: ребро ({step['edge']['u']}, {step['edge']['v']}) "
              f"вес {step['edge']['weight']} - {action_str}")
        print(f"  Текущий вес остова: {sum(e['weight'] for e in step['current_mst'])}")
    
    # Пример 3: Граф с несколькими компонентами связности
    print("\n\nПРИМЕР 3: ГРАФ С НЕСКОЛЬКИМИ КОМПОНЕНТАМИ СВЯЗНОСТИ")
    print("-" * 50)
    
    edges_example3 = [
        (1, 2, 3), (2, 3, 4), (3, 1, 5),  # Первая компонента
        (4, 5, 2), (5, 6, 3), (6, 4, 1),  # Вторая компонента
        (7, 8, 2), (8, 9, 3), (9, 7, 4)   # Третья компонента
    ]
    
    result3 = kruskal_mst(edges_example3)
    
    print(f"\nКомпоненты связности: {result3['connected_components']}")
    print(f"Количество компонент: {len(result3['connected_components'])}")
    print(f"Общий вес всех остовов: {result3['total_weight']}")
    
    # Пример 4: Использование из списков смежности
    print("\n\nПРИМЕР 4: ВХОДНЫЕ ДАННЫЕ В ВИДЕ СПИСКОВ СМЕЖНОСТИ")
    print("-" * 50)
    
    graph_adjacency = {
        1: [(2, 3), (3, 1), (4, 4)],
        2: [(1, 3), (3, 2), (5, 5)],
        3: [(1, 1), (2, 2), (4, 6)],
        4: [(1, 4), (3, 6), (5, 7)],
        5: [(2, 5), (4, 7)]
    }
    
    kruskal4 = KruskalAlgorithm()
    result_obj4 = kruskal4.find_mst_from_adjacency(graph_adjacency)
    
    print(f"\nОбщий вес остова: {result_obj4.total_weight}")
    print("Ребра минимального остова:")
    for edge in result_obj4.mst_edges:
        print(f"  ({edge.u}, {edge.v}) вес: {edge.weight}")
    
    # Пример 5: Формат для фронтенда
    print("\n\nПРИМЕР 5: ФОРМАТ ДЛЯ ФРОНТЕНДА")
    print("-" * 50)
    
    # Полный результат в формате JSON
    full_result = result_obj2.to_dict()
    
    print("\nСтруктура результата (ключи верхнего уровня):")
    for key in full_result.keys():
        if key != 'steps' and key != 'forest':
            print(f"  {key}: {type(full_result[key]).__name__}")
    
    print("\nСтатистика:")
    for key, value in full_result['statistics'].items():
        print(f"  {key}: {value}")
    
    # Пример 6: Сохранение результата в JSON (для передачи на фронтенд)
    print("\n\nПРИМЕР 6: СОХРАНЕНИЕ В JSON")
    print("-" * 50)
    
    # Сохраняем результат в JSON файл
    with open('kruskal_result.json', 'w', encoding='utf-8') as f:
        json.dump(full_result, f, indent=2, ensure_ascii=False)
    
    print("Результат сохранен в файл 'kruskal_result.json'")
    
    # Демонстрация загрузки из JSON
    with open('kruskal_result.json', 'r', encoding='utf-8') as f:
        loaded_result = json.load(f)
    
    print(f"\nЗагруженный результат:")
    print(f"  Общий вес: {loaded_result['total_weight']}")
    print(f"  Количество ребер: {loaded_result['statistics']['edges_count']}")


# Пример использования в веб-приложении
def example_web_usage():
    """Пример использования в веб-приложении"""
    
    # Эндпоинт для алгоритма Краскала
    @app.route('/kruskal', methods=['POST'])
    def kruskal_endpoint():
        try:
            data = request.json
            
            # Получаем граф из запроса
            # Формат 1: список ребер
            if 'edges' in data:
                edges = [(edge['u'], edge['v'], edge['weight']) 
                        for edge in data['edges']]
                vertices = data.get('vertices', None)
                result = kruskal_mst(edges, vertices)
            
            # Формат 2: списки смежности
            elif 'adjacency' in data:
                kruskal = KruskalAlgorithm()
                result_obj = kruskal.find_mst_from_adjacency(data['adjacency'])
                result = result_obj.to_dict()
            
            else:
                return jsonify({'error': 'Неверный формат данных'}), 400
            
            return jsonify(result)
            
        except Exception as e:
            return jsonify({'error': str(e)}), 400
    
    # Эндпоинт для получения шагов алгоритма
    @app.route('/kruskal/steps', methods=['POST'])
    def kruskal_steps_endpoint():
        data = request.json
        edges = [(edge['u'], edge['v'], edge['weight']) 
                for edge in data['edges']]
        vertices = data.get('vertices', None)
        
        kruskal = KruskalAlgorithm()
        result = kruskal.find_mst(edges, vertices)
        
        # Возвращаем только шаги для анимации
        steps_response = {
            'steps': result.steps,
            'total_weight': result.total_weight,
            'final_mst': [{'u': e.u, 'v': e.v, 'weight': e.weight} 
                         for e in result.mst_edges]
        }
        
        return jsonify(steps_response)


# Сигнатура возвращаемого значения для kruskal_mst():
"""
{
    'mst_edges': [
        {'u': Any, 'v': Any, 'weight': float},
        ...
    ],
    'total_weight': float,
    'connected_components': [[Any, ...], ...],
    'steps': [
        {
            'step': int,
            'edge': {'u': Any, 'v': Any, 'weight': float},
            'action': 'added' | 'skipped',
            'dsu_state': {'parent': Dict, 'rank': Dict},
            'current_mst': [{'u': Any, 'v': Any, 'weight': float}, ...]
        },
        ...
    ],
    'forest': {
        'vertex': [{'v': Any, 'weight': float}, ...],
        ...
    },
    'statistics': {
        'edges_count': int,
        'vertices_count': int,
        'components_count': int,
        'average_edge_weight': float
    }
}
"""

print("\n" + "=" * 70)
print("СИГНАТУРА ВОЗВРАЩАЕМОГО ЗНАЧЕНИЯ:")
print("=" * 70)
print("""
Основной метод kruskal_mst() возвращает словарь со следующей структурой:

1. 'mst_edges': список ребер минимального остова
2. 'total_weight': общий вес остова
3. 'connected_components': компоненты связности графа
4. 'steps': пошаговое выполнение алгоритма (для анимации)
5. 'forest': структура остова в виде списков смежности
6. 'statistics': статистическая информация

Для использования на фронтенде:
- Отправьте POST запрос с графом в формате JSON
- Получите результат и отобразите MST
- Используйте 'steps' для анимации процесса построения
""")