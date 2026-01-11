from collections import deque
from typing import List, Dict, Any


class Edge:
    """Структура ребра для алгоритма проталкивания предпотока."""

    def __init__(self, to: int, rev: int, cap: int):
        self.to = to  # куда ведёт ребро
        self.rev = rev  # индекс обратного ребра
        self.cap = cap  # остаточная пропускная способность
        self.flow = 0  # текущий поток

    def __repr__(self):
        return f"Edge(to={self.to}, cap={self.cap}, flow={self.flow})"


class PushRelabel:
    """Реализация алгоритма проталкивания предпотока."""

    def __init__(self, n: int):
        self.n = n
        self.graph: List[List[Edge]] = [[] for _ in range(n)]
        self.excess = [0] * n  # избыточный поток в каждой вершине
        self.height = [0] * n  # высота каждой вершины
        self.active = deque()  # очередь активных вершин

        # Для сохранения информации о рёбрах
        self.edges_info = []

    def add_edge(self, from_: int, to: int, cap: int):
        """
        Добавляет ребро from → to с пропускной способностью cap.
        Возвращает индекс ребра для последующего доступа.
        """
        edge_idx = len(self.edges_info)

        # Прямое ребро
        forward = Edge(to, len(self.graph[to]), cap)
        # Обратное ребро с нулевой пропускной способностью
        backward = Edge(from_, len(self.graph[from_]), 0)

        self.graph[from_].append(forward)
        self.graph[to].append(backward)

        # Сохраняем информацию о ребре
        self.edges_info.append({
            'id': edge_idx,
            'from': from_,
            'to': to,
            'capacity': cap,
            'flow': 0
        })

        return edge_idx

    def max_flow(self, source: int, sink: int) -> int:
        """Находит максимальный поток от источника source к стоку sink."""
        # Инициализация
        self._initialize_preflow(source)

        # Основной цикл: обрабатываем активные вершины
        while self.active:
            u = self.active.popleft()

            # Если в вершине всё ещё есть избыточный поток
            if self.excess[u] > 0:
                # Пытаемся протолкнуть поток или поднять высоту
                if not self._push_flow(u, sink):
                    self._relabel(u)
                    # После поднятия высоты вершина снова становится активной
                    if self.excess[u] > 0:
                        self.active.append(u)

        # Обновляем информацию о потоках в сохранённых данных
        self._update_edges_flow()

        # Максимальный поток равен избыточному потоку в стоке
        return self.excess[sink]

    def _initialize_preflow(self, source: int):
        """Инициализирует предпоток: 'накачивает' воду из источника."""
        # Источник получает максимальную высоту
        self.height[source] = self.n

        # Проталкиваем максимальный поток из источника во все соседние вершины
        for edge in self.graph[source]:
            if edge.cap > 0:
                # Отправляем всю доступную пропускную способность
                flow = edge.cap
                edge.flow += flow
                edge.cap -= flow

                # Увеличиваем пропускную способность обратного ребра
                self.graph[edge.to][edge.rev].cap += flow

                # Создаём избыточный поток в целевой вершине
                self.excess[edge.to] += flow
                self.excess[source] -= flow

                # Если целевая вершина получила избыточный поток, делаем её активной
                if self.excess[edge.to] > 0 and edge.to != source:
                    self.active.append(edge.to)

    def _push_flow(self, u: int, sink: int) -> bool:
        """Пытается протолкнуть поток из вершины u. Возвращает True, если удалось."""
        for edge in self.graph[u]:
            # Проверяем, является ли ребро допустимым
            if edge.cap > 0 and self.height[u] == self.height[edge.to] + 1:
                # Вычисляем количество потока для проталкивания
                push_flow = min(self.excess[u], edge.cap)

                # Обновляем поток и пропускные способности
                edge.flow += push_flow
                edge.cap -= push_flow
                self.graph[edge.to][edge.rev].cap += push_flow

                # Обновляем избыточные потоки
                self.excess[u] -= push_flow
                self.excess[edge.to] += push_flow

                # Если целевая вершина получила избыточный поток и это не сток,
                # добавляем её в очередь активных вершин
                if self.excess[edge.to] == push_flow and edge.to != sink:
                    self.active.append(edge.to)

                # Если весь избыточный поток протолкнут, возвращаем True
                if self.excess[u] == 0:
                    return True

        return False  # Не удалось протолкнуть поток

    def _relabel(self, u: int):
        """Поднимает высоту вершины u."""
        min_height = float('inf')

        # Находим минимальную высоту среди соседей с доступной пропускной способностью
        for edge in self.graph[u]:
            if edge.cap > 0:
                min_height = min(min_height, self.height[edge.to])

        # Поднимаем высоту на 1 выше минимальной найденной
        if min_height != float('inf'):
            self.height[u] = min_height + 1

    def _update_edges_flow(self):
        """Обновляет информацию о потоках в сохранённых данных рёбер."""
        # Проходим по всем вершинам и их рёбрам
        for u in range(self.n):
            for edge in self.graph[u]:
                # Находим только прямые рёбра (не обратные)
                if edge.cap + edge.flow > 0:  # Это прямое ребро
                    # Находим соответствующую запись в edges_info
                    for edge_info in self.edges_info:
                        if edge_info['from'] == u and edge_info['to'] == edge.to:
                            edge_info['flow'] = edge.flow
                            break

    def get_result(self, source: int, sink: int) -> Dict[str, Any]:
        """
        Возвращает структурированные результаты для фронтенда.
        """
        max_flow_value = self.excess[sink]

        # Подготовка информации о вершинах
        vertices = []
        for i in range(self.n):
            vertex_type = "source" if i == source else "sink" if i == sink else "intermediate"
            vertices.append({
                'id': i,
                'type': vertex_type,
                'height': self.height[i],
                'excess': self.excess[i],
                'label': f"V{i}"
            })

        # Подготовка информации о рёбрах
        edges = []
        for edge_info in self.edges_info:
            utilization = edge_info['flow'] / edge_info['capacity'] if edge_info['capacity'] > 0 else 0
            edges.append({
                'id': edge_info['id'],
                'from': edge_info['from'],
                'to': edge_info['to'],
                'capacity': edge_info['capacity'],
                'flow': edge_info['flow'],
                'residual': edge_info['capacity'] - edge_info['flow'],
                'utilization': round(utilization * 100, 2),  # в процентах
                'label': f"{edge_info['flow']}/{edge_info['capacity']}"
            })

        return {
            'maxFlow': max_flow_value,
            'vertices': vertices,
            'edges': edges,
            'source': source,
            'sink': sink,
            'stats': {
                'totalVertices': self.n,
                'totalEdges': len(edges),
                'flowUtilization': round(
                    max_flow_value / sum(e['capacity'] for e in edges if e['from'] == source) * 100,
                    2) if max_flow_value > 0 else 0
            }
        }

    def print_state(self):
        """Выводит текущее состояние для отладки."""
        print("Текущее состояние:")
        print("Вершина | Высота | Избыток")
        print("--------|--------|--------")
        for i in range(self.n):
            print(f"   {i}    |   {self.height[i]}    |   {self.excess[i]}")
        print()
