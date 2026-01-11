from typing import Dict, List, Tuple, Set, Optional, Union, Any
from enum import Enum


class ArcType(Enum):
    """Типы дуг/ребер при поиске в глубину"""
    TREE = "tree"       # древесная
    BACK = "back"       # обратная
    FORWARD = "forward" # прямая
    CROSS = "cross"     # перекрестная


class DFSResult:
    """Класс для хранения результатов поиска в глубину"""
    
    def __init__(self):
        # Основные массивы
        self.num: Dict[Any, int] = {}           # номер глубины
        self.ftr: Dict[Any, Any] = {}           # предок в дереве поиска
        self.tn: Dict[Any, int] = {}            # время пометки
        self.tk: Dict[Any, int] = {}            # время обработки
        
        # Классификация дуг
        self.arcs: Dict[ArcType, Set[Tuple[Any, Any]]] = {
            ArcType.TREE: set(),
            ArcType.BACK: set(),
            ArcType.FORWARD: set(),
            ArcType.CROSS: set()
        }
        
        # Дополнительная информация
        self.roots: List[Any] = []              # корни поиска
        self.dfs_order: List[Any] = []          # порядок обхода вершин
        self.components: List[List[Any]] = []   # компоненты связности (для неориентированного)
        self.has_cycles: bool = False          # содержит ли циклы
        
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