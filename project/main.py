from model import TreeBuilder
import json

def task2(m=5, N=100):
    print("ЗАДАНИЕ №2")
    print("=" * 60)
    print(f"Параметры: m = {m}, N = {N}, правило остановки = A")
    
    # Строим дерево
    builder = TreeBuilder(m=m, N=N)
    builder.build_tree()
    #Проверяем гистограмму с утверждением
    print(f"\n ПРОВЕРКА ГИСТОГРАММЫ:")
    frequencies = builder.validate_histogram( )
    
    # Строим гистограмму
    print(f"\n ГИСТОГРАММА:")
    builder.plot_histogram()
    # Вычисляем параметр α
    alpha = builder.calculate_alpha()
    
    # Выводим основную информацию
    print(f"\n РЕЗУЛЬТАТЫ ПОСТРОЕНИЯ ДЕРЕВА:")
    print(f" Общее число узлов (P): {len(builder.nodes)}")
    print(f" Число висячих узлов (B): {len(builder.hanging_nodes)}")
    print(f" Структурный параметр α = P/B = {alpha:.4f}")
    
    # Выводим дерево по уровням
    builder.print_tree_by_levels()
    
    # Таблица вершин
    builder.print_vertex_table()
    
     
    # Дополнительная статистика
    print(f"\n ДОПОЛНИТЕЛЬНАЯ СТАТИСТИКА:")
    print(f"Высота дерева: {max(builder.levels.keys())}")
    print(f"Среднее число потомков на узел: {builder.mean_count_children():.2f}")
    print("\n"*5)

def task3(m=5, N=100):
    print("ЗАДАНИЕ №3")
    print("=" * 60)
    print(f"Параметры: m = {m}, N = {N}, правило остановки = A")
    
    # Строим дерево
    builder = TreeBuilder(m=m, N=N) 
    builder.build_tree(is_random=False)
    # Вычисляем параметр α
    alpha = builder.calculate_alpha()
    
    # Выводим основную информацию
    print(f"\n РЕЗУЛЬТАТЫ ПОСТРОЕНИЯ ДЕРЕВА:")
    print(f" Общее число узлов (P): {len(builder.nodes)}")
    print(f" Число висячих узлов (B): {len(builder.hanging_nodes)}")
    print(f" Структурный параметр α = P/B = {alpha:.4f}")
    
    # Выводим дерево по уровням
    builder.print_tree_by_levels()
    # Таблица вершин
    builder.print_vertex_table()
    
    # Дополнительная статистика
    print(f"\n ДОПОЛНИТЕЛЬНАЯ СТАТИСТИКА:")
    print(f"Высота дерева: {max(builder.levels.keys())}")
    print(f"Среднее число потомков на узел: {len(builder.random_numbers) / len(builder.nodes):.2f}")
    print("\n"*5)

def task4(m=5, N=100 , R=1000):
    print("ЗАДАНИЕ №4")
    nodes_count = []
    hanging_nodes_count = []
    alfa = [] 
    levels = []
    for i in range(1000):
        P = 0
        while(P<N):
            builder = TreeBuilder(m=m, N=N)
            builder.build_tree()

            P = len(builder.nodes)
            B = len(builder.hanging_nodes)
        nodes_count.append(P)
        hanging_nodes_count.append(B)
        alfa.append(builder.calculate_alpha())
        levels.append(max(builder.levels.keys()))

    print("\n" + "="*80)
    print("ТАБЛИЦА РЕЗУЛЬТАТОВ ДЛЯ R СЛУЧАЙНЫХ ГРАФОВ")
    print("="*80)
    print(f"{'№ графа':<8} | {'Узлы (P)':<10} | {'Висячие (B)':<12} | {'α':<10} | {'Высота':<8}")
    print("-"*80)
    

    # Выводим первые 20 графов для примера
    for i in range(20):
        print(f"{i+1:<8} | {nodes_count[i]:<10} | {hanging_nodes_count[i]:<12} | {alfa[i]:<10.4f} | {levels[i]:<8}")

    print("="*80)
    print(f"Среднее число висячих вершин: {sum(hanging_nodes_count)/R}")

    M = sum(alfa)/len(alfa)
    D = sum((x - M) ** 2 for x in alfa) / len(alfa)

    print(f"Среднее значение параметра α = {M}")
    print(f"Дисперсия параметра α = {D}")
    print(f"СКО параметра α = {D**0.5}")
    print("\n"*5)

def task5(m=5, N=100):
    print("ЗАДАНИЕ №5")
    builder = TreeBuilder(m=m, N=N)
    builder.build_tree()
    builder.plot_alpha_history()
    
def start():
    with open('project/setting.json', 'r') as setting:
        setting_data = json.load(setting)

    # Проверка наличия всех необходимых аргументов
    required_keys = ["m", "N", "R", "num_task"]
    for key in required_keys:
        if key not in setting_data:
            print(f"\033[91m Отсутствует обязательный параметр: {key}\033[91m \033[0m")
            return

    # Проверка что все аргументы целочисленные
    for key in required_keys:
        if not isinstance(setting_data[key], int):
            print(f"\033[91m Параметр {key} должен быть целым числом, получен {type(setting_data[key])} \033[91m \033[0m")
            return

    m = setting_data["m"]
    N = setting_data["N"]
    R = setting_data["R"]
    task2(m,N)
    task3(m,N)
    task4(m,N, R)
    task5(m,N)

if __name__ == "__main__":
    start()