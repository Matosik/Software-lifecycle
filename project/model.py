import random
import matplotlib.pyplot as plt
from collections import defaultdict, deque
import csv


class Node:
    def __init__(self, id, parent_id=None, level=1):
        self.id = id 
        self.parent_id = parent_id
        self.level = level
        self.children = []
        self.is_hanging = False
        self.random_value = None 

class TreeBuilder:
    def __init__(self, m=5, N=100):
        self.m = m
        self.N = N
        self.nodes = {}
        self.hanging_nodes = []
        self.random_numbers = []  # для гистограммы
        self.next_id = 2
        self.levels = defaultdict(list)

        #
        self.alpha_history = []  # история значений α
        self.nodes_history = []   # история количества узлов
        self.hanging_history = [] # история висячих узлов
        
    def generate_random_children_count(self):
        """Генерирует случайное число потомков и сохраняет для гистограммы"""
        num = random.randint(0, self.m - 1)
        self.random_numbers.append(num)
        return num
    
    
    def build_tree(self, is_random=True):
        """Строит случайное дерево с сохранением истории параметров"""
        # Инициализация
        root = Node(1, level=1)
        if is_random:
            root.random_value = self.generate_random_children_count()
        else:
            root.random_value = self.m - 1
        self.nodes[1] = root
        self.levels[1].append(root)
        
        # Запись начального состояния
        self._update_history()
        
        queue = deque([1])
        
        while queue and len(self.nodes) < self.N:
            current_id = queue.popleft()
            current_node = self.nodes[current_id]
            
            # Генерируем число потомков
            if is_random:
                children_count = self.generate_random_children_count()
            else:
                children_count = self.m - 1
                
            if children_count == 0:
                current_node.is_hanging = True
                if current_id not in self.hanging_nodes:
                    self.hanging_nodes.append(current_id)
                self._update_history()  # Обновляем историю после изменения состояния
                continue
                
            # Создаем потомков
            for i in range(children_count):
                if len(self.nodes) >= self.N:
                    break

                child_id = self.next_id
                child_node = Node(
                    id=child_id,
                    parent_id=current_id,
                    level=current_node.level + 1
                )
                if is_random:
                    child_node.random_value = self.generate_random_children_count()
                else:
                    child_node.random_value = self.m - 1
                
                self.nodes[child_id] = child_node
                current_node.children.append(child_id)
                self.levels[child_node.level].append(child_node)
                queue.append(child_id)
                self.next_id += 1
                
                # Обновляем историю после добавления каждого узла
                self._update_history()
                
                if len(self.nodes) >= self.N:
                    break
        
        # Финальное обновление после завершения построения
        self._mark_hanging_nodes()
        self._update_history()

    def _update_history(self):
        """Обновляет историю параметров дерева.

        Для истории считаем висячими ВСЕ узлы, у которых пока нет потомков
        (len(children) == 0). Это включает как узлы, у которых
        датчик случайных чисел вернул 0, так и узлы, которые ещё не
        были обработаны из-за остановки по правилу A — тогда не будет
        резкого скачка в истории α.
        """
        total_nodes = len(self.nodes)

        # Для истории B считаем все узлы без детей (включая те, которые ещё не обработаны)
        hanging_nodes_count = sum(1 for node in self.nodes.values() if len(node.children) == 0)

        # Вычисляем текущее значение α (защита от деления на ноль)
        if hanging_nodes_count > 0:
            current_alpha = total_nodes / hanging_nodes_count
        else:
            current_alpha = float('inf')  # или 0 — в зависимости от желаемой семантики

        # Сохраняем в историю
        self.nodes_history.append(total_nodes)
        self.hanging_history.append(hanging_nodes_count)
        self.alpha_history.append(current_alpha)

    def plot_alpha_history(self, first_n=None):
        """Строит график истории изменения параметра α"""
        plt.figure(figsize=(12, 8))
        
        # Определяем данные для отображения
        if first_n is not None:
            display_alpha = self.alpha_history[:first_n]
            display_nodes = self.nodes_history[:first_n]
            display_hanging = self.hanging_history[:first_n]
            title_suffix = f" (первые {first_n} значений)"
        else:
            display_alpha = self.alpha_history
            display_nodes = self.nodes_history
            display_hanging = self.hanging_history
            title_suffix = ""
        
        # График α
        plt.subplot(2, 1, 1)
        plt.plot(display_alpha, 'b-', linewidth=2, label='α (P/B)')
        plt.title(f'История изменения параметра α{title_suffix}')
        plt.xlabel('Шаг построения')
        plt.ylabel('α = P/B')
        plt.grid(True, alpha=0.3)
        plt.legend()
        
        # Графики количества узлов
        plt.subplot(2, 1, 2)
        plt.plot(display_nodes, 'g-', linewidth=2, label='Все узлы (P)')
        plt.plot(display_hanging, 'r-', linewidth=2, label='Висячие узлы (B)')
        plt.xlabel('Шаг построения')
        plt.ylabel('Количество узлов')
        plt.title(f'Динамика количества узлов{title_suffix}')
        plt.grid(True, alpha=0.3)
        plt.legend()
        
        plt.tight_layout()
        plt.show()
        
        # Выводим финальные значения
        if display_alpha:
            print(f"\nФинальные значения для выбранного диапазона:")
            print(f"Всего узлов (P): {display_nodes[-1]}")
            print(f"Висячих узлов (B): {display_hanging[-1]}")
            print(f"α = P/B: {display_alpha[-1]:.4f}")

        
    def _mark_hanging_nodes(self):
        """Помечает висячие узлы после построения дерева"""
        for node_id, node in self.nodes.items():
            if not node.children and not node.is_hanging:
                node.is_hanging = True
                if node_id not in self.hanging_nodes:
                    self.hanging_nodes.append(node_id)
    
    def calculate_alpha(self):
        """Вычисляет параметр α для текущего финального состояния дерева.

        Для итогового α используем реальные висячие вершины: все вершины,
        у которых нет детей (таким образом корректно учитываются узлы,
        которые не успели дать потомков при остановке правила A).
        """
        P = len(self.nodes)  
        B = 0 
        for node in self.nodes.values():
            if len(node.children) == 0:  
                B += 1                   
        if B == 0:
            return float('inf') 
        return P / B
 
    
    def mean_count_children(self):
        parent_count = len(self.nodes) - len(self.hanging_nodes)
        summa = 0

        for node_id in sorted(self.nodes.keys()):
            node = self.nodes[node_id]
            summa += len(node.children)

        return summa/parent_count
    def validate_histogram(self):
        """Проверяет правильность гистограммы с помощью утверждения"""
        total_numbers = len(self.random_numbers)
        expected_count = total_numbers / self.m
        
        print(f"Проверка гистограммы:")
        print(f"Всего сгенерировано чисел: {total_numbers}")
        print(f"Ожидаемое количество каждого числа: {expected_count:.1f}")
        
        # Считаем частоты
        frequencies = {}
        for i in range(self.m):
            count = self.random_numbers.count(i)
            frequencies[i] = count
            deviation = abs(count - expected_count) / expected_count
            print(f"Число {i}: {count} раз (отклонение: {deviation:.2%})")
        
        # УТВЕРЖДЕНИЕ - проверка равномерности
        max_deviation = 0
        for count in frequencies.values():
            deviation = abs(count - expected_count) / expected_count
            if deviation > max_deviation:
                max_deviation = deviation
        
        #assert max_deviation < 0.2, f"Слишком большое отклонение: {max_deviation:.2%}"
        print(f"Максимальное отклонение: {max_deviation:.2%}")
        
        return frequencies
    
    def plot_histogram(self):
        """Строит гистограмму случайных чисел"""
        plt.figure(figsize=(10, 6))
        plt.hist(self.random_numbers, bins=range(self.m + 1), 
                alpha=0.7, color='skyblue', edgecolor='black', align='left')
        plt.title(f'Гистограмма распределения случайных чисел (m={self.m})')
        plt.xlabel('Число исходящих ребер')
        plt.ylabel('Частота')
        plt.xticks(range(self.m))
        plt.grid(axis='y', alpha=0.75)
        
        # Добавляем подписи значений
        for i in range(self.m):
            count = self.random_numbers.count(i)
            plt.text(i, count + 0.01 * len(self.random_numbers), 
                    str(count), ha='center', va='bottom')
        
        plt.tight_layout()
        plt.show()
    
    def print_vertex_table(self,filename="vertex_table.csv"):
        """Выводит таблицу вершин в требуемом формате и сохраняет в CSV"""
        # Вывод в консоль (оставляем ваш текущий код)
        print("\n" + "="*80)
        print("ТАБЛИЦА ВСЕХ ВЕРШИН")
        print("="*80)
        print(f"{'Вершина V_i':<12} | {'Входящие вершины':<18} | {'Исходящие вершины':<18} | {'Общая степень':<15}")
        print("-"*80)
        
        # Подготовка данных для CSV
        csv_data = []
        
        for node_id in sorted(self.nodes.keys()):
            node = self.nodes[node_id]
            
            # Входящие вершины (родитель)
            incoming = str(node.parent_id) if node.parent_id else "None"
            
            # Исходящие вершины (дети)
            outgoing = ", ".join(map(str, node.children)) if node.children else "None"
            
            # Общая степень вершины
            degree = len(node.children) + (1 if node.parent_id else 0)
            
            # Вывод в консоль
            print(f"{node_id:<12} | {incoming:<18} | {outgoing:<18} | {degree:<15}")
            
            # Сохранение данных для CSV
            csv_data.append([node_id, incoming, outgoing, degree])
        
        # Сохранение в CSV файл
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            # Записываем заголовки
            writer.writerow(['Вершина V_i', 'Входящие вершины', 'Исходящие вершины', 'Общая степень'])
            # Записываем данные
            writer.writerows(csv_data)
        
        print(f"\nТаблица также сохранена в файл: {filename}")
    
    def print_tree_by_levels(self):
        """Выводит дерево по уровням (дополнительно)"""
        print("\n ДЕРЕВО ПО УРОВНЯМ:")
        for level in sorted(self.levels.keys()):
            node_ids = [node.id for node in self.levels[level]]
            print(f"Уровень {level}: {node_ids}")
        
        print(f"\n ВИСЯЧИЕ УЗЛЫ: {sorted(self.hanging_nodes)}")
