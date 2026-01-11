# Этот файл содержит все алгоритмы из предоставленных файлов
# Скопируйте сюда содержимое всех Python файлов

from typing import Dict, List, Tuple, Set, Optional, Union, Any
from enum import Enum
from dataclasses import dataclass
import json
from typing import Dict, List, Tuple, Set, Optional, Union, Any
from enum import Enum


class ArcType(Enum):
    """Типы дуг/ребер при поиске в глубину"""
    TREE = "tree"  # древесная
    BACK = "back"  # обратная
    FORWARD = "forward"  # прямая
    CROSS = "cross"  # перекрестная


class DFSResult:
    """Класс для хранения результатов поиска в глубину"""

    def __init__(self):
        # Основные массивы
        self.num: Dict[Any, int] = {}  # номер глубины
        self.ftr: Dict[Any, Any] = {}  # предок в дереве поиска
        self.tn: Dict[Any, int] = {}  # время пометки
        self.tk: Dict[Any, int] = {}  # время обработки

        # Классификация дуг
        self.arcs: Dict[ArcType, Set[Tuple[Any, Any]]] = {
            ArcType.TREE: set(),
            ArcType.BACK: set(),
            ArcType.FORWARD: set(),
            ArcType.CROSS: set()
        }

        # Дополнительная информация
        self.roots: List[Any] = []  # корни поиска
        self.dfs_order: List[Any] = []  # порядок обхода вершин
        self.components: List[List[Any]] = []  # компоненты связности (для неориентированного)
        self.has_cycles: bool = False  # содержит ли циклы

    def to_dict(self) -> Dict[str, Any]:
        """Преобразование результатов в словарь для фронтенда"""
        return {
            # Основные массивы
            "num": self.num,
            "ftr": self.ftr,
            "tn": self.tn,
            "tk": self.tk,

            # Классификация дуг (преобразуем в списки для JSON)
            "arcs": {
                arc_type.value: list(arcs_set)
                for arc_type, arcs_set in self.arcs.items()
            },

            # Дополнительная информация
            "roots": self.roots,
            "dfs_order": self.dfs_order,
            "components": self.components,
            "has_cycles": self.has_cycles,

            # Статистика
            "statistics": {
                "vertices_count": len(self.num),
                "tree_arcs_count": len(self.arcs[ArcType.TREE]),
                "back_arcs_count": len(self.arcs[ArcType.BACK]),
                "forward_arcs_count": len(self.arcs[ArcType.FORWARD]),
                "cross_arcs_count": len(self.arcs[ArcType.CROSS]),
                "components_count": len(self.components)
            }
        }

    def get_tree_structure(self) -> Dict[Any, List[Any]]:
        """Получение структуры дерева поиска в глубину"""
        tree = {}
        for parent, child in self.arcs[ArcType.TREE]:
            if parent not in tree:
                tree[parent] = []
            tree[parent].append(child)
        return tree

    def get_vertex_info(self, vertex: Any) -> Dict[str, Any]:
        """Получение полной информации о вершине"""
        if vertex not in self.num:
            raise ValueError(f"Вершина {vertex} не найдена в графе")

        # Находим потомков
        descendants = []
        if vertex in self.tn:
            for v in self.num.keys():
                if (v != vertex and
                        self.tn.get(vertex, 0) < self.tn.get(v, float('inf')) <
                        self.tk.get(v, 0) < self.tk.get(vertex, float('inf'))):
                    descendants.append(v)

        # Находим предков
        ancestors = []
        current = vertex
        while current in self.ftr and self.ftr[current] != 0:
            ancestors.append(self.ftr[current])
            current = self.ftr[current]

        return {
            "vertex": vertex,
            "num": self.num.get(vertex, 0),
            "tn": self.tn.get(vertex, 0),
            "tk": self.tk.get(vertex, 0),
            "parent": self.ftr.get(vertex, 0) if self.ftr.get(vertex, 0) != 0 else None,
            "descendants": descendants,
            "ancestors": ancestors,
            "is_root": self.ftr.get(vertex, 0) == 0
        }


class DepthFirstSearch:
    """Реализация поиска в глубину с классификацией дуг"""

    def __init__(self):
        """Инициализация поиска в глубину"""
        self.graph: Optional[Dict[Any, List[Any]]] = None
        self.directed: bool = True
        self.result: Optional[DFSResult] = None

        # Счетчики
        self._time: int = 0
        self._k: int = 1

    def search(self,
               graph: Dict[Any, List[Any]],
               directed: bool = True,
               start_vertex: Optional[Any] = None) -> DFSResult:
        """
        Основной метод поиска в глубину

        Args:
            graph: Граф в виде списков смежности {вершина: [смежные вершины]}
            directed: Является ли граф ориентированным (по умолчанию True)
            start_vertex: Начальная вершина (если None, используется первая вершина)

        Returns:
            DFSResult: Объект с результатами поиска
        """
        # Инициализация
        self.graph = graph
        self.directed = directed
        self.result = DFSResult()

        # Инициализация массивов
        vertices = list(graph.keys())
        for v in vertices:
            self.result.num[v] = 0
            self.result.ftr[v] = 0
            self.result.tk[v] = 0

        # Сброс счетчиков
        self._time = 0
        self._k = 1

        # Поиск в глубину
        current_component = []

        # Если указана стартовая вершина
        if start_vertex is not None:
            if start_vertex not in graph:
                raise ValueError(f"Стартовая вершина {start_vertex} не найдена в графе")
            if self.result.num[start_vertex] == 0:
                self.result.roots.append(start_vertex)
                current_component = []
                self._dfs_visit(start_vertex, current_component)
                if current_component:
                    self.result.components.append(current_component)
        else:
            # Обход всех вершин
            for v in vertices:
                if self.result.num[v] == 0:
                    self.result.roots.append(v)
                    current_component = []
                    self._dfs_visit(v, current_component)
                    if current_component:
                        self.result.components.append(current_component)

        # Проверка на циклы
        self.result.has_cycles = len(self.result.arcs[ArcType.BACK]) > 0

        return self.result

    def _dfs_visit(self, vertex: Any, component: List[Any]) -> None:
        """Рекурсивная процедура обхода вершины"""
        # Шаг 1: время пометки
        self._time += 1
        self.result.tn[vertex] = self._time
        component.append(vertex)
        self.result.dfs_order.append(vertex)

        # Шаг 2: присвоение номера глубины
        self.result.num[vertex] = self._k
        self._k += 1

        # Шаг 3: обработка смежных вершин
        if vertex in self.graph:
            for neighbor in self.graph[vertex]:
                if self.result.num[neighbor] == 0:
                    # Древесная дуга/ребро
                    self.result.ftr[neighbor] = vertex
                    self.result.arcs[ArcType.TREE].add((vertex, neighbor))
                    self._dfs_visit(neighbor, component)
                else:
                    # Классификация нетревесных дуг/ребер
                    self._classify_arc(vertex, neighbor)

        # Время обработки
        self._time += 1
        self.result.tk[vertex] = self._time

    def _classify_arc(self, u: Any, v: Any) -> None:
        """Классификация дуги/ребра"""
        if self.directed:
            # Для орграфа
            if self.result.num[v] > self.result.num[u]:
                # Прямая дуга
                if (u, v) not in self.result.arcs[ArcType.TREE]:
                    self.result.arcs[ArcType.FORWARD].add((u, v))
            else:
                if self.result.tk[v] == 0:
                    # Обратная дуга
                    self.result.arcs[ArcType.BACK].add((u, v))
                else:
                    # Перекрестная дуга
                    self.result.arcs[ArcType.CROSS].add((u, v))
        else:
            # Для неориентированного графа
            if (self.result.num[v] < self.result.num[u] and
                    self.result.ftr.get(u, 0) != v):
                # Обратное ребро (только если не является родителем)
                # Добавляем в обе стороны для неориентированного графа
                self.result.arcs[ArcType.BACK].add((u, v))

    def get_path(self, from_vertex: Any, to_vertex: Any) -> Optional[List[Any]]:
        """
        Получение пути от одной вершины к другой в дереве поиска

        Args:
            from_vertex: Начальная вершина
            to_vertex: Конечная вершина

        Returns:
            Список вершин пути или None если путь не существует
        """
        if self.result is None:
            return None

        # Проверяем, является ли to_vertex потомком from_vertex
        if not (self.result.tn.get(from_vertex, 0) <
                self.result.tn.get(to_vertex, float('inf')) <
                self.result.tk.get(to_vertex, 0) <
                self.result.tk.get(from_vertex, float('inf'))):
            return None

        # Восстанавливаем путь от потомка к предку
        path = []
        current = to_vertex
        while current != 0:
            path.append(current)
            if current == from_vertex:
                break
            current = self.result.ftr.get(current, 0)

        # Разворачиваем путь от предка к потомку
        return list(reversed(path)) if path else None


# Фабричный метод для удобного создания и использования
def perform_dfs(graph: Dict[Any, List[Any]],
                directed: bool = True,
                start_vertex: Optional[Any] = None) -> Dict[str, Any]:
    """
    Выполняет поиск в глубину и возвращает результаты в удобном формате

    Args:
        graph: Граф в виде списков смежности
        directed: Ориентированный ли граф
        start_vertex: Начальная вершина (опционально)

    Returns:
        Dict с результатами в формате для фронтенда
    """
    dfs = DepthFirstSearch()
    result = dfs.search(graph, directed, start_vertex)
    return result.to_dict()


# Примеры использования с четкой сигнатурой
if __name__ == "__main__":
    # Пример 1: Орграф
    print("=" * 60)
    print("ПРИМЕР 1: ОРИЕНТИРОВАННЫЙ ГРАФ")
    print("=" * 60)

    graph1 = {
        1: [2, 6],
        2: [3, 4, 5],
        3: [1, 5],
        4: [5],
        5: [4],
        6: [7],
        7: [6]
    }

    # Способ 1: Использование фабричного метода
    result1 = perform_dfs(graph1, directed=True)
    print("\nРезультаты поиска (способ 1 - фабричный метод):")
    print(f"Корни поиска: {result1['roots']}")
    print(f"Порядок обхода: {result1['dfs_order']}")
    print(f"Древесные дуги: {result1['arcs']['tree'][:5]}...")  # Показываем первые 5
    print(f"Содержит циклы: {result1['has_cycles']}")

    # Способ 2: Использование класса напрямую
    dfs1 = DepthFirstSearch()
    result_obj1 = dfs1.search(graph1, directed=True)

    print("\nДетальная информация о вершинах (способ 2):")
    for v in [1, 2, 3]:
        info = result_obj1.get_vertex_info(v)
        print(f"Вершина {v}: num={info['num']}, tn={info['tn']}, tk={info['tk']}, "
              f"предок={info['parent']}")

    # Пример 2: Неориентированный граф с указанием стартовой вершины
    print("\n" + "=" * 60)
    print("ПРИМЕР 2: НЕОРИЕНТИРОВАННЫЙ ГРАФ")
    print("=" * 60)

    graph2 = {
        1: [2, 4],
        2: [1, 3],
        3: [2, 4, 7],
        4: [1, 3, 5],
        5: [4, 6, 7],
        6: [5, 7],
        7: [3, 5, 6]
    }

    result2 = perform_dfs(graph2, directed=False, start_vertex=1)

    print("\nРезультаты поиска (со стартовой вершиной 1):")
    print(f"Корни: {result2['roots']}")
    print(f"Компоненты связности: {result2['components']}")
    print(f"Древесные ребра: {sorted(result2['arcs']['tree'])}")
    print(f"Обратные ребра: {sorted(result2['arcs']['back'])}")

    # Пример 3: Получение пути в дереве
    print("\n" + "=" * 60)
    print("ПРИМЕР 3: ПОИСК ПУТИ В ДЕРЕВЕ")
    print("=" * 60)

    dfs3 = DepthFirstSearch()
    result_obj3 = dfs3.search(graph2, directed=False)

    path = dfs3.get_path(1, 7)
    print(f"Путь от 1 до 7 в дереве поиска: {path}")

    # Пример 4: Анализ результатов
    print("\n" + "=" * 60)
    print("ПРИМЕР 4: ПОЛНЫЙ АНАЛИЗ РЕЗУЛЬТАТОВ")
    print("=" * 60)

    # Преобразуем в словарь для демонстрации структуры
    full_result = result_obj3.to_dict()

    print("\nСтруктура результата (ключи верхнего уровня):")
    for key in full_result.keys():
        if key != "arcs" and key != "statistics":
            print(f"  {key}: {type(full_result[key]).__name__}")

    print("\nСтатистика:")
    for key, value in full_result["statistics"].items():
        print(f"  {key}: {value}")

    print("\nДерево поиска в глубину:")
    tree_structure = result_obj3.get_tree_structure()
    for parent, children in sorted(tree_structure.items()):
        print(f"  {parent} -> {sorted(children)}")

    # Пример 5: Проверка леммы о цикличности
    print("\n" + "=" * 60)
    print("ПРИМЕР 5: ПРОВЕРКА ЦИКЛОВ")
    print("=" * 60)

    # Граф без циклов (дерево)
    acyclic_graph = {
        1: [2, 3],
        2: [1, 4, 5],
        3: [1, 6],
        4: [2],
        5: [2],
        6: [3]
    }

    result_acyclic = perform_dfs(acyclic_graph, directed=False)
    print(f"\nГраф без циклов:")
    print(f"  Обратные ребра: {result_acyclic['arcs']['back']}")
    print(f"  Содержит циклы: {result_acyclic['has_cycles']}")

    # Граф с циклами
    cyclic_graph = {
        1: [2, 3],
        2: [1, 3],
        3: [1, 2, 4],
        4: [3]
    }

    result_cyclic = perform_dfs(cyclic_graph, directed=False)
    print(f"\nГраф с циклами:")
    print(f"  Обратные ребра: {result_cyclic['arcs']['back']}")
    print(f"  Содержит циклы: {result_cyclic['has_cycles']}")
# Этот файл содержит все алгоритмы из предоставленных файлов

from typing import Dict, List, Tuple, Set, Optional, Union, Any
from enum import Enum
from dataclasses import dataclass
import json


# ... (остальной код остается без изменений) ...

# ==================== Алгоритм Краскала (НОВАЯ РЕАЛИЗАЦИЯ) ====================
class UnionFind:
    """Система непересекающихся множеств (DSU) - реализация Find и Union"""

    def __init__(self, vertices: List[Any]):
        """
        Инициализация DSU (шаг 2 алгоритма)

        Args:
            vertices: список вершин графа
        """
        self.ftr: Dict[Any, Any] = {}  # массив предков (ftr[i])
        self.rnk: Dict[Any, int] = {}  # массив рангов (rnk[i])

        for vertex in vertices:
            self.ftr[vertex] = vertex  # ftr[i] := i
            self.rnk[vertex] = 0  # rnk[i] := 0

    def Find(self, i: Any) -> Any:
        """
        Функция Find(i) из алгоритма

        Args:
            i: вершина

        Returns:
            представитель множества
        """
        # Строка 1: if i ≠ ftr[i]
        if i != self.ftr[i]:
            # Строка 2: ftr[i] := Find(ftr[i])
            self.ftr[i] = self.Find(self.ftr[i])
        # Строка 3: RETURN ftr[i]
        return self.ftr[i]

    def Union(self, r: Any, s: Any) -> bool:
        """
        Функция Union(r,s) из алгоритма

        Args:
            r, s: представители множеств

        Returns:
            True если множества были объединены
        """
        # Строка 1: if rnk[r] ≥ rnk[s]
        if self.rnk[r] >= self.rnk[s]:
            # then ftr[s] := r
            self.ftr[s] = r
            # if rnk[r] = rnk[s] then rnk[r] := rnk[r] + 1
            if self.rnk[r] == self.rnk[s]:
                self.rnk[r] += 1
        else:
            # else ftr[r] := s
            self.ftr[r] = s

        return True


class KruskalAlgorithm:
    """Реализация алгоритма Краскала строго по методичке"""

    def __init__(self):
        self.edges: List[Tuple[Any, Any, float]] = []
        self.vertices: List[Any] = []
        self.result: Dict[str, Any] = {}

    def kruskal(self,
                edges: List[Tuple[Any, Any, float]],
                vertices: Optional[List[Any]] = None) -> Dict[str, Any]:
        """
        Алгоритм 11. Построение минимального остова. Алгоритм Краскала.

        Args:
            edges: список ребер в формате [(i, j, вес), ...]
            vertices: список вершин (опционально)

        Returns:
            Словарь с результатами
        """
        # Определяем множество вершин
        if vertices is None:
            vertex_set = set()
            for u, v, _ in edges:
                vertex_set.add(u)
                vertex_set.add(v)
            self.vertices = sorted(list(vertex_set))
        else:
            self.vertices = vertices

        self.edges = edges

        # Шаг 1: UT := nil (пустое множество)
        UT: List[Tuple[Any, Any, float]] = []

        # Шаг 2: Инициализация DSU
        uf = UnionFind(self.vertices)

        # Сохраняем начальное состояние
        steps = [{
            'iteration': 0,
            'edge': None,
            'ftr': uf.ftr.copy(),
            'rnk': uf.rnk.copy(),
            'UT': UT.copy(),
            'action': 'init'
        }]

        # Шаг 3: Упорядочить ребра по весам
        sorted_edges = sorted(edges, key=lambda x: x[2])

        # Шаг 4-7: Основной цикл
        iteration = 0
        for edge in sorted_edges:
            iteration += 1
            i, j, weight = edge

            # Сохраняем состояние до обработки ребра
            ftr_before = uf.ftr.copy()
            rnk_before = uf.rnk.copy()
            UT_before = UT.copy()

            # Шаг 5: if Find(i) ≠ Find(j)
            if uf.Find(i) != uf.Find(j):
                # Шаг 6: UT ← (i,j)
                UT.append((i, j, weight))

                # Шаг 7: Union(Find(i), Find(j))
                uf.Union(uf.Find(i), uf.Find(j))

                action = 'added'
            else:
                action = 'skipped'

            # Сохраняем шаг
            steps.append({
                'iteration': iteration,
                'edge': {'u': i, 'v': j, 'weight': weight},
                'ftr_before': ftr_before,
                'rnk_before': rnk_before,
                'ftr_after': uf.ftr.copy(),
                'rnk_after': uf.rnk.copy(),
                'UT_before': UT_before,
                'UT_after': UT.copy(),
                'action': action
            })

        # Подготавливаем результат
        self._prepare_result(UT, steps, uf)

        return self.result

    def _prepare_result(self,
                        UT: List[Tuple[Any, Any, float]],
                        steps: List[Dict],
                        uf: UnionFind) -> None:
        """Подготовка результатов в формате для фронтенда"""

        # Вычисляем общий вес
        total_weight = sum(weight for _, _, weight in UT)

        # Определяем компоненты связности
        components_dict: Dict[Any, List[Any]] = {}
        for vertex in self.vertices:
            root = uf.Find(vertex)
            if root not in components_dict:
                components_dict[root] = []
            components_dict[root].append(vertex)
        components = list(components_dict.values())

        # Строим структуру остова (списки смежности)
        forest: Dict[Any, List[Dict[str, Any]]] = {}
        for u, v, weight in UT:
            if u not in forest:
                forest[u] = []
            if v not in forest:
                forest[v] = []

            forest[u].append({'v': v, 'weight': weight})
            forest[v].append({'v': u, 'weight': weight})

        # Форматируем ребра для JSON
        mst_edges = [{'u': u, 'v': v, 'weight': weight}
                     for u, v, weight in UT]

        # Форматируем шаги для JSON
        formatted_steps = []
        for step in steps:
            formatted_step = {
                'iteration': step['iteration'],
                'action': step['action'],
                'UT': [{'u': u, 'v': v, 'weight': w}
                       for u, v, w in step.get('UT_after', [])]
            }

            if step['edge'] is not None:
                formatted_step['edge'] = step['edge']
                formatted_step['ftr_before'] = step['ftr_before']
                formatted_step['rnk_before'] = step['rnk_before']
                formatted_step['ftr_after'] = step['ftr_after']
                formatted_step['rnk_after'] = step['rnk_after']

            formatted_steps.append(formatted_step)

        # Собираем итоговый результат
        self.result = {
            # Основные результаты
            'mst_edges': mst_edges,
            'total_weight': total_weight,
            'connected_components': components,

            # Шаги алгоритма
            'steps': formatted_steps,

            # Структура остова
            'forest': forest,

            # Исходные данные
            'input': {
                'vertices': self.vertices,
                'edges': [{'u': u, 'v': v, 'weight': w}
                          for u, v, w in self.edges],
                'edges_count': len(self.edges),
                'vertices_count': len(self.vertices)
            },

            # Статистика
            'statistics': {
                'mst_edges_count': len(UT),
                'vertices_count': len(self.vertices),
                'components_count': len(components),
                'total_weight': total_weight,
                'average_edge_weight': total_weight / len(UT) if UT else 0,
                'is_connected': len(components) == 1
            }
        }


# Фабричная функция для удобного использования (сохраняем старый интерфейс)
def kruskal_mst(edges: List[Tuple[Any, Any, float]],
                vertices: Optional[List[Any]] = None) -> Dict[str, Any]:
    """
    Функция для построения минимального остовного дерева алгоритмом Краскала

    Args:
        edges: список ребер [(u, v, weight), ...]
        vertices: список вершин (опционально)

    Returns:
        Словарь с результатами
    """
    algorithm = KruskalAlgorithm()
    return algorithm.kruskal(edges, vertices)


# ... (остальной код остается без изменений) ...

# ==================== Алгоритм Форда-Беллмана ====================
# ... (существующий код Форда-Беллмана остается без изменений) ...

# ==================== Максимальный поток ====================
# ... (существующий код максимального потока остается без изменений) ...

# ==================== Компоненты сильной связности ====================
# ... (существующий код SCC остается без изменений) ...

from typing import Dict, List, Tuple, Set, Optional, Union, Any
import json
from enum import Enum


class GraphType(Enum):
    """Тип графа"""
    DIRECTED = "directed"
    UNDIRECTED = "undirected"


class FordBellmanResult:
    """Класс для хранения результатов алгоритма Форда-Беллмана"""

    def __init__(self):
        # Основные массивы из алгоритма
        self.distances: Dict[Any, float] = {}  # массив l (расстояния)
        self.predecessors: Dict[Any, Any] = {}  # массив ftr (предшественники)

        # Дополнительная информация
        self.has_negative_cycle: bool = False  # наличие контура отрицательного веса
        self.success: bool = True  # успешное выполнение
        self.iterations: List[Dict] = []  # шаги алгоритма для визуализации
        self.shortest_paths: Dict[Any, List[Any]] = {}  # все кратчайшие пути
        self.negative_cycle: List[Any] = []  # найденный контур отрицательного веса

        # Статистика
        self.iterations_count: int = 0
        self.relaxations_count: int = 0
        self.total_time: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразование результатов в словарь для фронтенда

        Returns:
            Dict с результатами в формате JSON
        """
        # Преобразуем расстояния (заменяем бесконечность на None)
        distances_formatted = {}
        for vertex, dist in self.distances.items():
            distances_formatted[vertex] = dist if dist != float('inf') else None

        # Преобразуем предшественников (заменяем None на null)
        predecessors_formatted = {}
        for vertex, pred in self.predecessors.items():
            predecessors_formatted[vertex] = pred if pred is not None else None

        # Форматируем кратчайшие пути
        paths_formatted = {}
        for target, path in self.shortest_paths.items():
            paths_formatted[str(target)] = path if path else []

        return {
            # Основные результаты
            'distances': distances_formatted,
            'predecessors': predecessors_formatted,
            'has_negative_cycle': self.has_negative_cycle,
            'success': self.success,
            'negative_cycle': self.negative_cycle,

            # Кратчайшие пути
            'shortest_paths': paths_formatted,

            # Шаги алгоритма (только последние N для экономии памяти)
            'iterations': self.iterations[-10:] if self.iterations else [],

            # Статистика
            'statistics': {
                'iterations_count': self.iterations_count,
                'relaxations_count': self.relaxations_count,
                'vertices_count': len(self.distances),
                'edges_count': self.relaxations_count // max(self.iterations_count, 1),
                'has_paths_to_all': all(d != float('inf') for d in self.distances.values())
            }
        }

    def get_shortest_path(self, target: Any) -> Tuple[List[Any], float]:
        """
        Получение кратчайшего пути до целевой вершины

        Args:
            target: целевая вершина

        Returns:
            (путь, расстояние)
        """
        if target not in self.distances:
            raise ValueError(f"Вершина {target} не найдена")

        if self.distances[target] == float('inf'):
            return [], float('inf')

        # Восстанавливаем путь от целевой вершины к начальной
        path = []
        current = target

        # Проверяем наличие циклов
        visited = set()
        while current is not None:
            if current in visited:
                # Обнаружен цикл
                cycle_start = path.index(current)
                cycle = path[cycle_start:] + [current]
                raise ValueError(f"Обнаружен цикл в пути: {cycle}")

            visited.add(current)
            path.append(current)

            if current == self.predecessors.get(current, None):
                break

            current = self.predecessors.get(current, None)

        # Разворачиваем путь (от начальной к целевой)
        path.reverse()

        # Проверяем, что начальная вершина в пути
        if not path:
            return [], self.distances[target]

        return path, self.distances[target]

    def get_distance_matrix(self) -> Dict[Any, Dict[Any, float]]:
        """
        Получение матрицы расстояний (только достижимые вершины)

        Returns:
            Матрица расстояний {source: {target: distance}}
        """
        matrix = {}
        start_vertex = None

        # Находим начальную вершину (у которой предшественник None)
        for vertex, pred in self.predecessors.items():
            if pred is None and self.distances[vertex] == 0:
                start_vertex = vertex
                break

        if start_vertex is None:
            return matrix

        matrix[start_vertex] = {}
        for target in self.distances:
            if target != start_vertex and self.distances[target] != float('inf'):
                matrix[start_vertex][target] = self.distances[target]

        return matrix


class Edge:
    """Класс для представления дуги графа"""

    def __init__(self, u: Any, v: Any, weight: float):
        """
        Инициализация дуги

        Args:
            u: начальная вершина
            v: конечная вершина
            weight: вес дуги
        """
        self.u = u
        self.v = v
        self.weight = weight

    def __repr__(self) -> str:
        return f"({self.u}→{self.v}):{self.weight}"

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, Edge):
            return False
        return self.u == other.u and self.v == other.v and self.weight == other.weight

    def __hash__(self) -> int:
        return hash((self.u, self.v, self.weight))


class FordBellmanAlgorithm:
    """Реализация алгоритма Форда-Беллмана для поиска кратчайших путей"""

    def __init__(self):
        self.edges: List[Edge] = []
        self.vertices: List[Any] = []
        self.start_vertex: Optional[Any] = None
        self.result: Optional[FordBellmanResult] = None

    def find_shortest_paths(self,
                            edges: List[Tuple[Any, Any, float]],
                            start_vertex: Any,
                            vertices: Optional[List[Any]] = None) -> FordBellmanResult:
        """
        Основной метод алгоритма Форда-Беллмана

        Args:
            edges: список дуг в формате [(u, v, weight), ...]
            start_vertex: начальная вершина s
            vertices: список всех вершин (опционально)

        Returns:
            FordBellmanResult: объект с результатами
        """
        # Инициализация
        self.result = FordBellmanResult()
        self.start_vertex = start_vertex

        # Преобразуем дуги
        self.edges = [Edge(u, v, weight) for u, v, weight in edges]

        # Определяем множество вершин
        if vertices is None:
            vertex_set = set()
            for edge in self.edges:
                vertex_set.add(edge.u)
                vertex_set.add(edge.v)
            self.vertices = sorted(list(vertex_set))
        else:
            self.vertices = vertices

        # Проверяем, что начальная вершина есть в графе
        if start_vertex not in self.vertices:
            raise ValueError(f"Начальная вершина {start_vertex} не найдена в графе")

        # Шаг 1-2 алгоритма: инициализация меток
        for vertex in self.vertices:
            self.result.distances[vertex] = float('inf')  # l[i] :=
            self.result.predecessors[vertex] = None  # ftr[i] не определен

        self.result.distances[start_vertex] = 0  # l[s] := 0
        self.result.predecessors[start_vertex] = None

        # Шаг 3-7: основной цикл (n-1 итераций)
        n = len(self.vertices)
        iteration_changed = True

        for k in range(1, n):  # k := 1 to n-1
            if not iteration_changed:
                # Если на предыдущей итерации ничего не изменилось, можно остановиться
                break

            iteration_changed = False
            self.result.iterations_count += 1

            # Сохраняем состояние до итерации
            prev_distances = self.result.distances.copy()
            prev_predecessors = self.result.predecessors.copy()

            # Шаг 4-7: цикл пересчета меток по всем дугам
            for edge in self.edges:
                self.result.relaxations_count += 1

                i = edge.u
                j = edge.v
                w = edge.weight

                # Шаг 5-7: если l[i] + c(i,j) < l[j]
                if self.result.distances[i] != float('inf'):
                    new_distance = self.result.distances[i] + w

                    if new_distance < self.result.distances[j]:
                        # Обновляем расстояние и предшественника
                        self.result.distances[j] = new_distance
                        self.result.predecessors[j] = i
                        iteration_changed = True

            # Сохраняем шаг для визуализации
            step_info = self._create_step_info(k, prev_distances, prev_predecessors)
            self.result.iterations.append(step_info)

        # Шаг 8-10: проверка на контуры отрицательного веса
        negative_cycle_found = False

        for edge in self.edges:
            i = edge.u
            j = edge.v
            w = edge.weight

            if self.result.distances[i] != float('inf'):
                if self.result.distances[i] + w < self.result.distances[j]:
                    negative_cycle_found = True
                    # Находим контур отрицательного веса
                    cycle = self._find_negative_cycle(j)
                    self.result.negative_cycle = cycle
                    break

        if negative_cycle_found:
            # Алгоритм возвращает False (контур отрицательного веса найден)
            self.result.success = False
            self.result.has_negative_cycle = True
        else:
            # Алгоритм возвращает True (дерево кратчайших путей построено)
            self.result.success = True
            self.result.has_negative_cycle = False

            # Строим все кратчайшие пути
            self._build_all_shortest_paths()

        return self.result

    def _create_step_info(self,
                          iteration: int,
                          prev_distances: Dict[Any, float],
                          prev_predecessors: Dict[Any, Any]) -> Dict[str, Any]:
        """Создание информации о шаге алгоритма"""
        changes = []

        for vertex in self.vertices:
            if (self.result.distances[vertex] != prev_distances[vertex] or
                    self.result.predecessors[vertex] != prev_predecessors[vertex]):
                old_dist = prev_distances[vertex]
                new_dist = self.result.distances[vertex]
                old_pred = prev_predecessors[vertex]
                new_pred = self.result.predecessors[vertex]

                changes.append({
                    'vertex': vertex,
                    'old_distance': old_dist if old_dist != float('inf') else None,
                    'new_distance': new_dist if new_dist != float('inf') else None,
                    'old_predecessor': old_pred,
                    'new_predecessor': new_pred
                })

        return {
            'iteration': iteration,
            'distances': {v: d if d != float('inf') else None
                          for v, d in self.result.distances.items()},
            'predecessors': self.result.predecessors.copy(),
            'changes': changes,
            'changes_count': len(changes)
        }

    def _find_negative_cycle(self, start_vertex: Any) -> List[Any]:
        """
        Поиск контура отрицательного веса

        Args:
            start_vertex: вершина, для которой обнаружено улучшение

        Returns:
            Список вершин в контуре
        """
        # Используем алгоритм Флойда для обнаружения цикла
        visited = set()
        current = start_vertex
        path = []

        while current not in visited:
            visited.add(current)
            path.append(current)
            current = self.result.predecessors[current]

            if current is None:
                break

        if current is not None and current in visited:
            # Нашли цикл
            cycle_start = path.index(current)
            cycle = path[cycle_start:] + [current]
            return cycle

        return []

    def _build_all_shortest_paths(self) -> None:
        """Построение всех кратчайших путей из начальной вершины"""
        for vertex in self.vertices:
            if vertex != self.start_vertex and self.result.distances[vertex] != float('inf'):
                try:
                    path, _ = self.result.get_shortest_path(vertex)
                    self.result.shortest_paths[vertex] = path
                except ValueError:
                    # Пропускаем вершины с циклами
                    pass

    def find_shortest_paths_from_adjacency(self,
                                           graph: Dict[Any, List[Tuple[Any, float]]],
                                           start_vertex: Any) -> FordBellmanResult:
        """
        Построение кратчайших путей из графа, заданного списками смежности

        Args:
            graph: граф в виде {вершина: [(сосед, вес), ...]}
            start_vertex: начальная вершина

        Returns:
            FordBellmanResult: объект с результатами
        """
        # Преобразуем в список дуг
        edges_set = set()
        vertices = set()

        for u, neighbors in graph.items():
            vertices.add(u)
            for v, weight in neighbors:
                vertices.add(v)
                edges_set.add((u, v, weight))

        edges = list(edges_set)
        return self.find_shortest_paths(edges, start_vertex, list(vertices))


# Фабричный метод для удобного использования
def ford_bellman(edges: List[Tuple[Any, Any, float]],
                 start_vertex: Any,
                 vertices: Optional[List[Any]] = None) -> Dict[str, Any]:
    """
    Выполняет алгоритм Форда-Беллмана и возвращает результаты

    Args:
        edges: список дуг [(u, v, weight), ...]
        start_vertex: начальная вершина s
        vertices: список всех вершин (опционально)

    Returns:
        Dict с результатами в формате для фронтенда
    """
    algorithm = FordBellmanAlgorithm()
    result = algorithm.find_shortest_paths(edges, start_vertex, vertices)
    return result.to_dict()


# Примеры использования
if __name__ == "__main__":
    print("=" * 80)
    print("АЛГОРИТМ ФОРДА-БЕЛЛМАНА - КРАТЧАЙШИЕ ПУТИ С ОТРИЦАТЕЛЬНЫМИ ВЕСАМИ")
    print("=" * 80)

    # Пример 1: Граф из методички (Рис. 26)
    print("\nПРИМЕР 1: ГРАФ ИЗ МЕТОДИЧКИ (РИС. 26)")
    print("-" * 60)

    # Дуги графа из рис. 26: (начало, конец, вес)
    edges_example1 = [
        (1, 2, 6), (1, 3, 7), (1, 4, 8),
        (2, 3, -1), (2, 5, 5),
        (3, 4, -4), (3, 5, 9),
        (4, 2, 2), (4, 5, -3),
        (5, 1, 7), (5, 3, -6)
    ]

    start_vertex1 = 1
    vertices1 = [1, 2, 3, 4, 5]

    # Способ 1: Использование фабричного метода
    result1 = ford_bellman(edges_example1, start_vertex1, vertices1)

    print(f"\nНачальная вершина: {start_vertex1}")
    print(f"Успешно выполнен: {result1['success']}")
    print(f"Контур отрицательного веса: {result1['has_negative_cycle']}")

    print("\nРасстояния от начальной вершины:")
    for vertex, distance in sorted(result1['distances'].items()):
        dist_str = distance if distance is not None else "inf"
        print(f"  до {vertex}: {dist_str}")

    print("\nПредшественники в кратчайших путях:")
    for vertex, pred in sorted(result1['predecessors'].items()):
        pred_str = pred if pred is not None else "-"
        print(f"  {vertex} ← {pred_str}")

    # Способ 2: Использование класса напрямую для получения путей
    print("\n\nПРИМЕР 2: ПОЛУЧЕНИЕ КОНКРЕТНЫХ ПУТЕЙ")
    print("-" * 60)

    algorithm2 = FordBellmanAlgorithm()
    result_obj2 = algorithm2.find_shortest_paths(edges_example1, start_vertex1, vertices1)

    print("\nКратчайшие пути:")
    for target in [2, 3, 4, 5]:
        try:
            path, distance = result_obj2.get_shortest_path(target)
            dist_str = distance if distance != float('inf') else "inf"
            print(f"  {start_vertex1} → {target}: {path} (длина: {dist_str})")
        except ValueError as e:
            print(f"  {start_vertex1} → {target}: Ошибка - {e}")

    # Пример 3: Граф с контуром отрицательного веса
    print("\n\nПРИМЕР 3: ГРАФ С КОНТУРОМ ОТРИЦАТЕЛЬНОГО ВЕСА")
    print("-" * 60)

    edges_example3 = [
        (1, 2, 1),
        (2, 3, -2),
        (3, 4, -2),
        (4, 2, 1)  # Контур 2→3→4→2 с весом -3
    ]

    result3 = ford_bellman(edges_example3, 1)

    print(f"\nУспешно выполнен: {result3['success']}")
    print(f"Контур отрицательного веса: {result3['has_negative_cycle']}")
    if result3['negative_cycle']:
        print(f"Найденный контур: {result3['negative_cycle']}")

    # Пример 4: Подробные шаги алгоритма
    print("\n\nПРИМЕР 4: ПОДРОБНЫЕ ШАГИ АЛГОРИТМА")
    print("-" * 60)

    # Простой граф для демонстрации шагов
    edges_example4 = [
        (1, 2, 4),
        (1, 3, 2),
        (2, 3, -1),
        (2, 4, 3),
        (3, 4, 1)
    ]

    algorithm4 = FordBellmanAlgorithm()
    result_obj4 = algorithm4.find_shortest_paths(edges_example4, 1)

    print("\nШаги алгоритма (первые 2 итерации):")
    for step in result_obj4.iterations[:2]:
        print(f"\nИтерация {step['iteration']}:")
        print("  Расстояния:", {k: (v if v is not None else "inf")
                                for k, v in step['distances'].items()})
        print("  Изменения:", step['changes_count'])

        for change in step['changes'][:3]:  # Показываем первые 3 изменения
            old_dist = change['old_distance']
            new_dist = change['new_distance']
            old_dist_str = old_dist if old_dist is not None else "inf"
            new_dist_str = new_dist if new_dist is not None else "inf"
            print(f"    Вершина {change['vertex']}: {old_dist_str} → {new_dist_str}")

    # Пример 5: Граф с недостижимыми вершинами
    print("\n\nПРИМЕР 5: ГРАФ С НЕДОСТИЖИМЫМИ ВЕРШИНАМИ")
    print("-" * 60)

    edges_example5 = [
        (1, 2, 3),
        (2, 3, 4),
        (4, 5, 2)  # Вершины 4,5 недостижимы из 1
    ]

    result5 = ford_bellman(edges_example5, 1)

    print("\nРасстояния:")
    for vertex, distance in sorted(result5['distances'].items()):
        dist_str = distance if distance is not None else "inf"
        print(f"  до {vertex}: {dist_str}")

    # Пример 6: Формат для фронтенда
    print("\n\nПРИМЕР 6: ПОЛНЫЙ ФОРМАТ ДЛЯ ФРОНТЕНДА")
    print("-" * 60)

    full_result = result_obj2.to_dict()

    print("\nСтруктура результата:")
    for key in ['distances', 'predecessors', 'shortest_paths', 'statistics']:
        print(f"  {key}: {type(full_result[key]).__name__}")

    print("\nСтатистика:")
    for key, value in full_result['statistics'].items():
        print(f"  {key}: {value}")

    # Пример 7: Сохранение в JSON
    print("\n\nПРИМЕР 7: СОХРАНЕНИЕ РЕЗУЛЬТАТОВ В JSON")
    print("-" * 60)

    with open('ford_bellman_result.json', 'w', encoding='utf-8') as f:
        json.dump(full_result, f, indent=2, ensure_ascii=False)

    print("Результат сохранен в файл 'ford_bellman_result.json'")


print("\n" + "=" * 80)
print("РЕАЛИЗАЦИЯ АЛГОРИТМА ФОРДА-БЕЛЛМАНА")
print("=" * 80)
print("""
Алгоритм реализован строго по методичке:

Шаг 1-2: Инициализация меток
  for i:=1 to n do l[i] := 
  l[s] := 0

Шаг 3-7: Основной цикл (n-1 раз)
  for k:=1 to n-1 do
    for (i,j)U do
      if l[i] + c(i,j) < l[j] then
        l[j] := l[i] + c(i,j)
        ftr[j] := i

Шаг 8-11: Проверка на контуры отрицательного веса
  for (i,j)U do
    if l[i] + c(i,j) < l[j] then
      return False  // контур отрицательного веса
  return True  // успешно

Сложность алгоритма: O(n·m)
""")


class PushRelabelMaxFlow:
    """
    Класс для нахождения максимального потока алгоритмом проталкивания предпотока
    """

    def __init__(self, n, source, sink):
        """
        Инициализация класса

        Args:
            n (int): количество вершин (0-indexed)
            source (int): исток
            sink (int): сток
        """
        self.n = n
        self.source = source
        self.sink = sink

        # Матрица пропускных способностей
        self.capacity = [[0] * n for _ in range(n)]

        # Матрица потока
        self.flow = [[0] * n for _ in range(n)]

        # Высота вершин
        self.height = [0] * n

        # Избыточный поток
        self.excess = [0] * n

        # Список смежности
        self.adj = [[] for _ in range(n)]

        # Флаг активности вершин
        self.active = [False] * n

        # Очередь для активных вершин
        self.queue = []

    def add_edge(self, u, v, cap):
        """
        Добавление ориентированного ребра с пропускной способностью

        Args:
            u (int): начальная вершина
            v (int): конечная вершина
            cap (int): пропускная способность
        """
        self.capacity[u][v] += cap
        if self.capacity[u][v] > 0:
            if v not in self.adj[u]:
                self.adj[u].append(v)
            if u not in self.adj[v]:
                self.adj[v].append(u)

    def _push(self, u, v):
        """
        Операция проталкивания потока от u к v

        Returns:
            bool: True если поток был протолкнут
        """
        # Количество потока, которое можно протолкнуть
        flow_amount = min(self.excess[u], self.capacity[u][v] - self.flow[u][v])

        if flow_amount <= 0:
            return False

        # Обновляем поток
        self.flow[u][v] += flow_amount
        self.flow[v][u] -= flow_amount

        # Обновляем избытки
        self.excess[u] -= flow_amount
        self.excess[v] += flow_amount

        # Активируем вершину v если она не сток
        if v != self.sink and v != self.source and not self.active[v]:
            self.active[v] = True
            self.queue.append(v)

        return True

    def _relabel(self, u):
        """
        Операция подъема высоты вершины u
        """
        # Находим минимальную высоту среди соседей, куда можно протолкнуть поток
        min_height = float('inf')

        for v in self.adj[u]:
            if self.capacity[u][v] - self.flow[u][v] > 0:
                min_height = min(min_height, self.height[v])

        # Поднимаем высоту вершины
        if min_height != float('inf'):
            self.height[u] = min_height + 1

    def _discharge(self, u):
        """
        Операция разгрузки вершины u
        """
        while self.excess[u] > 0:
            pushed = False

            # Пытаемся протолкнуть поток ко всем соседям
            for v in self.adj[u]:
                if self.height[u] == self.height[v] + 1:
                    if self._push(u, v):
                        pushed = True
                        break

            # Если не удалось протолкнуть, поднимаем вершину
            if not pushed:
                self._relabel(u)
                break

    def get_max_flow(self):
        """
        Нахождение максимального потока

        Returns:
            dict: {
                'max_flow': значение максимального потока,
                'flow_matrix': матрица потока,
                'residual_graph': остаточная сеть
            }
        """
        # Инициализация
        self.height[self.source] = self.n
        self.excess[self.source] = float('inf')

        # Инициализируем предпоток из истока
        for v in self.adj[self.source]:
            if self.capacity[self.source][v] > 0:
                flow_amount = self.capacity[self.source][v]
                self.flow[self.source][v] = flow_amount
                self.flow[v][self.source] = -flow_amount
                self.excess[v] = flow_amount
                self.excess[self.source] -= flow_amount

                # Активируем вершину v
                if v != self.sink:
                    self.active[v] = True
                    self.queue.append(v)

        # Основной цикл алгоритма
        while self.queue:
            u = self.queue.pop(0)
            self.active[u] = False
            self._discharge(u)

        # Вычисляем величину максимального потока
        max_flow = 0
        for v in self.adj[self.source]:
            max_flow += self.flow[self.source][v]

        # Строим остаточную сеть
        residual = [[self.capacity[i][j] - self.flow[i][j] for j in range(self.n)]
                    for i in range(self.n)]

        return {
            'max_flow': max_flow,
            'flow_matrix': [row.copy() for row in self.flow],
            'residual_graph': residual
        }

    def get_min_cut(self):
        """
        Нахождение минимального разреза

        Returns:
            tuple: (множество вершин достижимых из истока в остаточной сети,
                    значение минимального разреза)
        """
        # Получаем максимальный поток
        result = self.get_max_flow()

        # Находим вершины, достижимые из истока в остаточной сети
        visited = [False] * self.n
        stack = [self.source]
        visited[self.source] = True

        while stack:
            u = stack.pop()
            for v in self.adj[u]:
                if not visited[v] and self.capacity[u][v] - self.flow[u][v] > 0:
                    visited[v] = True
                    stack.append(v)

        # Вычисляем пропускную способность разреза
        cut_capacity = 0
        for i in range(self.n):
            for j in range(self.n):
                if visited[i] and not visited[j] and self.capacity[i][j] > 0:
                    cut_capacity += self.capacity[i][j]

        # Возвращаем множество вершин и пропускную способность
        reachable = [i for i in range(self.n) if visited[i]]

        return reachable, cut_capacity


# Пример использования класса PushRelabelMaxFlow
def example_max_flow():
    """
    Пример использования класса для нахождения максимального потока
    """
    # Создаем сеть с 6 вершинами
    n = 6
    source = 0
    sink = 5

    pr = PushRelabelMaxFlow(n, source, sink)

    # Добавляем ребра с пропускными способностями
    edges = [
        (0, 1, 16),
        (0, 2, 13),
        (1, 2, 10),
        (1, 3, 12),
        (2, 1, 4),
        (2, 4, 14),
        (3, 2, 9),
        (3, 5, 20),
        (4, 3, 7),
        (4, 5, 4)
    ]

    for u, v, cap in edges:
        pr.add_edge(u, v, cap)

    # Находим максимальный поток
    result = pr.get_max_flow()

    print(f"Максимальный поток: {result['max_flow']}")

    print("\nМатрица потока:")
    for i in range(n):
        print(f"  Из вершины {i}: {result['flow_matrix'][i]}")

    print("\nОстаточная сеть:")
    for i in range(n):
        print(f"  Из вершины {i}: {result['residual_graph'][i]}")

    # Находим минимальный разрез
    reachable, cut_capacity = pr.get_min_cut()
    print(f"\nМинимальный разрез:")
    print(f"  Вершины достижимые из истока: {reachable}")
    print(f"  Пропускная способность разреза: {cut_capacity}")

    return result

example_max_flow()


class StronglyConnectedComponents:
    """
    Класс для нахождения сильно связных компонент орграфа
    Использует алгоритм Косарайю
    Вершины нумеруются с 1 до n (1-indexed)
    """

    def __init__(self, n):
        """
        Инициализация класса

        Args:
            n (int): количество вершин в графе (вершины от 1 до n)
        """
        self.n = n
        # Создаём массивы на n+1 элементов, чтобы использовать индексы 1..n
        self.graph = [[] for _ in range(n + 1)]  # Исходный граф
        self.reverse_graph = [[] for _ in range(n + 1)]  # Транспонированный граф
        self.visited = [False] * (n + 1)  # Посещённые вершины
        self.order = []  # Порядок вершин по времени выхода
        self.component = [-1] * (n + 1)  # Принадлежность к компоненте
        self.components = []  # Список всех компонент
        self.component_count = 0  # Количество компонент

    def add_edge(self, u, v):
        """
        Добавление ориентированного ребра от u к v

        Args:
            u (int): начальная вершина (1-indexed)
            v (int): конечная вершина (1-indexed)
        """
        self.graph[u].append(v)
        self.reverse_graph[v].append(u)

    def _dfs1(self, v):
        """
        Первый обход в глубину для получения порядка вершин
        """
        self.visited[v] = True
        for to in self.graph[v]:
            if not self.visited[to]:
                self._dfs1(to)
        self.order.append(v)

    def _dfs2(self, v, component_id):
        """
        Второй обход в глубину на транспонированном графе
        """
        self.visited[v] = True
        self.component[v] = component_id
        self.components[component_id].append(v)

        for to in self.reverse_graph[v]:
            if not self.visited[to]:
                self._dfs2(to, component_id)

    def find_components(self):
        """
        Нахождение всех сильно связных компонент

        Returns:
            dict: {
                'count': количество компонент,
                'components': список компонент (каждая - список вершин),
                'vertex_component': массив принадлежности вершин к компонентам (индексы 1..n)
            }
        """
        # Шаг 1: Первый обход в глубину
        self.visited = [False] * (self.n + 1)
        self.order = []

        # Обходим все вершины от 1 до n
        for i in range(1, self.n + 1):
            if not self.visited[i]:
                self._dfs1(i)

        # Шаг 2: Второй обход в глубину на транспонированном графе
        self.visited = [False] * (self.n + 1)
        self.component = [-1] * (self.n + 1)
        self.components = []
        self.component_count = 0

        # Обходим вершины в порядке убывания времени выхода
        for v in reversed(self.order):
            if not self.visited[v]:
                self.components.append([])
                self._dfs2(v, self.component_count)
                self.component_count += 1

        # Возвращаем результат в удобном формате
        return {
            'count': self.component_count,
            'components': self.components,
            'vertex_component': self.component.copy()
        }

    def get_condensation_graph(self):
        """
        Построение графа конденсации

        Returns:
            tuple: (граф конденсации, массив размеров компонент)
        """
        comp_count = self.component_count
        cond_graph = [set() for _ in range(comp_count)]
        comp_sizes = [len(comp) for comp in self.components]

        # Проходим по всем вершинам графа (от 1 до n)
        for v in range(1, self.n + 1):
            for to in self.graph[v]:
                if self.component[v] != self.component[to]:
                    cond_graph[self.component[v]].add(self.component[to])

        # Преобразуем set в list для удобства
        cond_graph = [list(adj) for adj in cond_graph]

        return cond_graph, comp_sizes


# Пример использования класса StronglyConnectedComponents (1-indexed)
def example_scc():
    """
    Пример использования класса для нахождения сильно связных компонент
    Вершины нумеруются с 1
    """
    # Создаем граф с 8 вершинами (вершины 1, 2, 3, ..., 8)
    n = 8  # 8 вершин, пронумерованных от 1 до 8
    scc = StronglyConnectedComponents(n)

    # Добавляем ребра (ориентированные)
    edges = [
        (1, 2), (2, 5), (5, 1),  # Цикл 1-2-5
        (5, 6), (6, 7), (7, 6),  # Цикл 6-7
        (2, 3), (3, 8), (8, 4),  # Путь
        (4, 3), (7, 8), (7, 3)
    ]

    for u, v in edges:
        scc.add_edge(u, v)

    # Находим сильно связные компоненты
    result = scc.find_components()

    print(f"Количество сильно связных компонент: {result['count']}")
    print("Компоненты (вершины 1-indexed):")
    for i, comp in enumerate(result['components']):
        print(f"  Компонента {i}: {sorted(comp)}")

    print(f"\nПринадлежность вершин к компонентам (вершины 1..{n}):")
    for v in range(1, n + 1):
        print(f"  Вершина {v} -> компонента {result['vertex_component'][v]}")

    # Получаем граф конденсации
    cond_graph, comp_sizes = scc.get_condensation_graph()
    print(f"\nГраф конденсации:")
    for i, adj in enumerate(cond_graph):
        print(f"  Компонента {i} (размер {comp_sizes[i]}, вершины {result['components'][i]}) -> {adj}")

    return result


if __name__ == "__main__":
    example_scc()
# ... Вставьте весь код из файлов pvg.py, kraskal.py, ford_belman.py,
# PushRelabelMaxFlow.py и StronglyConnectedComponents.py сюда ...

# Или импортируйте их как отдельные модули