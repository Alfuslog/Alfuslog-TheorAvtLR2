class StronglyConnectedComponents:
    """
    Класс для нахождения сильно связных компонент орграфа
    Использует алгоритм Косарайю
    """

    def __init__(self, n):
        """
        Инициализация класса

        Args:
            n (int): количество вершин в графе
        """
        self.n = n
        self.graph = [[] for _ in range(n)]  # Исходный граф
        self.reverse_graph = [[] for _ in range(n)]  # Транспонированный граф
        self.visited = [False] * n
        self.order = []  # Порядок вершин по времени выхода
        self.component = [-1] * n  # Принадлежность к компоненте
        self.components = []  # Список всех компонент
        self.component_count = 0  # Количество компонент

    def add_edge(self, u, v):
        """
        Добавление ориентированного ребра от u к v

        Args:
            u (int): начальная вершина (0-indexed)
            v (int): конечная вершина (0-indexed)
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
                'vertex_component': массив принадлежности вершин к компонентам
            }
        """
        # Шаг 1: Первый обход в глубину
        self.visited = [False] * self.n
        self.order = []

        for i in range(self.n):
            if not self.visited[i]:
                self._dfs1(i)

        # Шаг 2: Второй обход в глубину на транспонированном графе
        self.visited = [False] * self.n
        self.component = [-1] * self.n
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

        for v in range(self.n):
            for to in self.graph[v]:
                if self.component[v] != self.component[to]:
                    cond_graph[self.component[v]].add(self.component[to])

        # Преобразуем set в list для удобства
        cond_graph = [list(adj) for adj in cond_graph]

        return cond_graph, comp_sizes


# Пример использования класса StronglyConnectedComponents
def example_scc():
    """
    Пример использования класса для нахождения сильно связных компонент
    """
    # Создаем граф с 8 вершинами
    n = 8
    scc = StronglyConnectedComponents(n)

    # Добавляем ребра (ориентированные)
    edges = [
        (0, 1), (1, 2), (2, 7),  # Цикл 0-1-2
        (7, 3), (3, 2), (6, 7),  # Цикл 3-4
        (1, 4), (4, 0), (4, 5),  # Цикл 5-6-7
        (5, 6), (6, 5), (1, 5), (6, 2)
    ]

    for u, v in edges:
        scc.add_edge(u, v)

    # Находим сильно связные компоненты
    result = scc.find_components()

    print(f"Количество сильно связных компонент: {result['count']}")
    print("Компоненты:")
    for i, comp in enumerate(result['components']):
        print(f"  Компонента {i}: {sorted(comp)}")

    print(f"\nПринадлежность вершин к компонентам:")
    for v in range(n):
        print(f"  Вершина {v} -> компонента {result['vertex_component'][v]}")

    # Получаем граф конденсации
    cond_graph, comp_sizes = scc.get_condensation_graph()
    print(f"\nГраф конденсации:")
    for i, adj in enumerate(cond_graph):
        print(f"  Компонента {i} (размер {comp_sizes[i]}) -> {adj}")

    return result

example_scc()