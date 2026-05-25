import random
from collections import deque
import heapq

class Labirinto:
    def __init__(self, cols=20, rows=20):
        self.cols = cols
        self.rows = rows
        self.paredes_removidas = set()
        self.gerar_labirinto()

    def in_bounds(self, x, y):
        return 0 <= x < self.cols and 0 <= y < self.rows

    def gerar_labirinto(self, algoritmo="DFS"):
        self.paredes_removidas.clear()
        if algoritmo == "Prim":
            self._gerar_prim()
        elif algoritmo == "Kruskal":
            self._gerar_kruskal()
        elif algoritmo == "Eller":
            self._gerar_eller()
        elif algoritmo == "Div. Recursiva":
            self._gerar_divisao_recursiva()
        else: # Padrão: DFS
            self._gerar_dfs()

    def _gerar_dfs(self):
        visited = set()
        stack = [(0, 0)]
        visited.add((0, 0))

        while stack:
            x, y = stack[-1]
            vizinhos = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
            vizinhos = [v for v in vizinhos if self.in_bounds(v[0], v[1]) and v not in visited]
            
            if not vizinhos:
                stack.pop()
                continue
                
            nx, ny = random.choice(vizinhos)
            self.paredes_removidas.add(frozenset({(x, y), (nx, ny)}))
            visited.add((nx, ny))
            stack.append((nx, ny))

    def _gerar_prim(self):
        visited = set()
        start = (0, 0)
        visited.add(start)
        
        # Lista de paredes representadas por (célula_visitada, vizinho_não_visitado)
        paredes = []
        for nx, ny in [(1, 0), (0, 1)]:
            paredes.append((start, (nx, ny)))
            
        while paredes:
            visitada, vizinho = random.choice(paredes)
            paredes.remove((visitada, vizinho))
            
            if vizinho not in visited:
                self.paredes_removidas.add(frozenset({visitada, vizinho}))
                visited.add(vizinho)
                
                vx, vy = vizinho
                for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                    nx, ny = vx + dx, vy + dy
                    if self.in_bounds(nx, ny) and (nx, ny) not in visited:
                        paredes.append((vizinho, (nx, ny)))

    def _gerar_kruskal(self):
        parent = {}
        for x in range(self.cols):
            for y in range(self.rows):
                parent[(x, y)] = (x, y)
                
        def find(cell):
            if parent[cell] == cell:
                return cell
            parent[cell] = find(parent[cell])
            return parent[cell]
            
        def union(cell1, cell2):
            root1 = find(cell1)
            root2 = find(cell2)
            if root1 != root2:
                parent[root1] = root2
                return True
            return False
            
        todas_paredes = []
        for x in range(self.cols):
            for y in range(self.rows):
                if x < self.cols - 1:
                    todas_paredes.append(((x, y), (x + 1, y)))
                if y < self.rows - 1:
                    todas_paredes.append(((x, y), (x, y + 1)))
                    
        random.shuffle(todas_paredes)
        
        for cell1, cell2 in todas_paredes:
            if union(cell1, cell2):
                self.paredes_removidas.add(frozenset({cell1, cell2}))

    def _gerar_eller(self):
        row_sets = [i for i in range(self.cols)]
        next_set_id = self.cols
        
        for y in range(self.rows):
            # Conexões horizontais
            for x in range(self.cols - 1):
                if row_sets[x] != row_sets[x+1]:
                    if y == self.rows - 1 or random.choice([True, False]):
                        self.paredes_removidas.add(frozenset({(x, y), (x + 1, y)}))
                        old_set = row_sets[x+1]
                        new_set = row_sets[x]
                        row_sets = [new_set if s == old_set else s for s in row_sets]
                        
            if y == self.rows - 1:
                break
                
            # Conexões verticais para a próxima linha
            next_row_sets = [None] * self.cols
            sets_in_row = {}
            for x, s in enumerate(row_sets):
                if s not in sets_in_row:
                    sets_in_row[s] = []
                sets_in_row[s].append(x)
                
            for s, columns in sets_in_row.items():
                num_conn = random.randint(1, len(columns))
                conn_cols = random.sample(columns, num_conn)
                
                for x in conn_cols:
                    self.paredes_removidas.add(frozenset({(x, y), (x, y + 1)}))
                    next_row_sets[x] = s
                    
            for x in range(self.cols):
                if next_row_sets[x] is None:
                    next_row_sets[x] = next_set_id
                    next_set_id += 1
                    
            row_sets = next_row_sets

    def _gerar_divisao_recursiva(self):
        # Abre todas as conexões (labirinto vazio de paredes internas)
        for x in range(self.cols):
            for y in range(self.rows):
                if x < self.cols - 1:
                    self.paredes_removidas.add(frozenset({(x, y), (x + 1, y)}))
                if y < self.rows - 1:
                    self.paredes_removidas.add(frozenset({(x, y), (x, y + 1)}))
                    
        def dividir(x, y, w, h):
            if w < 2 or h < 2:
                return
                
            horizontal = False
            if w > h:
                horizontal = False
            elif h > w:
                horizontal = True
            else:
                horizontal = random.choice([True, False])
                
            if horizontal:
                wy = y + random.randint(0, h - 2)
                px = x + random.randint(0, w - 1)
                
                for cx in range(x, x + w):
                    if cx != px:
                        self.paredes_removidas.discard(frozenset({(cx, wy), (cx, wy + 1)}))
                        
                dividir(x, y, w, wy - y + 1)
                dividir(x, wy + 1, w, y + h - (wy + 1))
            else:
                wx = x + random.randint(0, w - 2)
                py = y + random.randint(0, h - 1)
                
                for cy in range(y, y + h):
                    if cy != py:
                        self.paredes_removidas.discard(frozenset({(wx, cy), (wx + 1, cy)}))
                        
                dividir(x, y, wx - x + 1, h)
                dividir(wx + 1, y, x + w - (wx + 1), h)
                
        dividir(0, 0, self.cols, self.rows)

    def bfs_solver(self, start, goal):
        direcoes = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        fila = deque([(start, [start])])
        visitados = {start}

        while fila:
            (cx, cy), caminho = fila.popleft()
            if (cx, cy) == goal:
                return caminho

            for dx, dy in direcoes:
                nx, ny = cx + dx, cy + dy
                if not self.in_bounds(nx, ny) or (nx, ny) in visitados:
                    continue
                if frozenset({(cx, cy), (nx, ny)}) not in self.paredes_removidas:
                    continue
                
                visitados.add((nx, ny))
                fila.append(((nx, ny), caminho + [(nx, ny)]))
        return []

    def mapear_todos_os_caminhos(self, goal):
        direcoes = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        fila = deque([(goal, [goal])])
        tabela_rotas = {goal: [goal]}

        while fila:
            (cx, cy), caminho = fila.popleft()
            for dx, dy in direcoes:
                nx, ny = cx + dx, cy + dy
                if not self.in_bounds(nx, ny) or (nx, ny) in tabela_rotas:
                    continue
                if frozenset({(cx, cy), (nx, ny)}) not in self.paredes_removidas:
                    continue
                
                caminho_novo = [(nx, ny)] + caminho
                tabela_rotas[(nx, ny)] = caminho_novo
                fila.append(((nx, ny), caminho_novo))
        return tabela_rotas

    def _distancia_manhattan(self, a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def a_star_solver(self, start, goal):
        open_set = []
        heapq.heappush(open_set, (0 + self._distancia_manhattan(start, goal), 0, start, [start]))
        visitados = {start: 0} # cell -> g_score
        
        while open_set:
            f, g, current, caminho = heapq.heappop(open_set)
            
            if current == goal:
                return caminho
                
            if g > visitados.get(current, float('inf')):
                continue
                
            cx, cy = current
            direcoes = [(1, 0), (-1, 0), (0, 1), (0, -1)]
            for dx, dy in direcoes:
                nx, ny = cx + dx, cy + dy
                if not self.in_bounds(nx, ny):
                    continue
                if frozenset({(cx, cy), (nx, ny)}) not in self.paredes_removidas:
                    continue
                    
                new_g = g + 1
                if new_g < visitados.get((nx, ny), float('inf')):
                    visitados[(nx, ny)] = new_g
                    h = self._distancia_manhattan((nx, ny), goal)
                    f_score = new_g + h
                    heapq.heappush(open_set, (f_score, new_g, (nx, ny), caminho + [(nx, ny)]))
                    
        return []

    def treinar_q_learning(self):
        q_table = {}
        for x in range(self.cols):
            for y in range(self.rows):
                q_table[(x, y)] = [0.0, 0.0, 0.0, 0.0]

        # Hiperparametros
        alpha = 0.1       # taxa de aprendizado
        gamma = 0.9       # fator de desconto
        epsilon = 0.3     # exploracao
        episodes = 2500   # numero de episodios
        max_steps = 150   # maximo de passos por episodio

        direcoes = {
            0: (0, -1), # UP
            1: (0, 1),  # DOWN
            2: (-1, 0), # LEFT
            3: (1, 0)   # RIGHT
        }

        goal = (self.cols - 1, self.rows - 1)

        for episode in range(episodes):
            eps = epsilon * (1 - episode / episodes)
            # Escolhe estado inicial aleatorio para explorar todo o espaco
            state = (random.randint(0, self.cols - 1), random.randint(0, self.rows - 1))
            
            for step in range(max_steps):
                if state == goal:
                    break

                if random.random() < eps:
                    action = random.randint(0, 3)
                else:
                    q_vals = q_table[state]
                    max_q = max(q_vals)
                    best_actions = [a for a, q in enumerate(q_vals) if q == max_q]
                    action = random.choice(best_actions)

                dx, dy = direcoes[action]
                next_state = (state[0] + dx, state[1] + dy)

                if self.in_bounds(next_state[0], next_state[1]) and frozenset({state, next_state}) in self.paredes_removidas:
                    reward = -1
                    if next_state == goal:
                        reward = 100
                    
                    best_next_q = max(q_table[next_state])
                    q_table[state][action] += alpha * (reward + gamma * best_next_q - q_table[state][action])
                    state = next_state
                else:
                    reward = -5
                    q_table[state][action] += alpha * (reward + gamma * max(q_table[state]) - q_table[state][action])

        return q_table

    def extrair_caminho_q_learning(self, start, q_table):
        caminho = [start]
        state = start
        goal = (self.cols - 1, self.rows - 1)
        visited = {start}

        direcoes = {
            0: (0, -1), # UP
            1: (0, 1),  # DOWN
            2: (-1, 0), # LEFT
            3: (1, 0)   # RIGHT
        }

        for _ in range(self.cols * self.rows * 2):
            if state == goal:
                return caminho

            q_vals = q_table.get(state, [0.0, 0.0, 0.0, 0.0])
            sorted_actions = sorted(range(4), key=lambda a: q_vals[a], reverse=True)
            
            moved = False
            for action in sorted_actions:
                dx, dy = direcoes[action]
                next_state = (state[0] + dx, state[1] + dy)
                
                if (self.in_bounds(next_state[0], next_state[1]) and 
                    frozenset({state, next_state}) in self.paredes_removidas and 
                    next_state not in visited):
                    
                    state = next_state
                    visited.add(state)
                    caminho.append(state)
                    moved = True
                    break
            
            if not moved:
                break

        if state == goal:
            return caminho
        else:
            return self.bfs_solver(start, goal)

    def bfs_solver_detalhado(self, start, goal):
        import time
        t_start = time.perf_counter()
        
        direcoes = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        fila = deque([start])
        visitados_ordem = []
        parent_map = {start: None}
        visitados_set = {start}
        
        while fila:
            curr = fila.popleft()
            visitados_ordem.append(curr)
            
            if curr == goal:
                break
                
            cx, cy = curr
            for dx, dy in direcoes:
                nx, ny = cx + dx, cy + dy
                if not self.in_bounds(nx, ny) or (nx, ny) in visitados_set:
                    continue
                if frozenset({(cx, cy), (nx, ny)}) not in self.paredes_removidas:
                    continue
                    
                visitados_set.add((nx, ny))
                parent_map[(nx, ny)] = curr
                fila.append((nx, ny))
                
        caminho = []
        if goal in parent_map:
            curr = goal
            while curr is not None:
                caminho.append(curr)
                curr = parent_map[curr]
            caminho.reverse()
            
        t_end = time.perf_counter()
        exec_time_ms = (t_end - t_start) * 1000.0
        return caminho, visitados_ordem, parent_map, exec_time_ms

    def a_star_solver_detalhado(self, start, goal):
        import time
        t_start = time.perf_counter()
        
        open_set = []
        heapq.heappush(open_set, (0 + self._distancia_manhattan(start, goal), 0, start))
        
        visitados_ordem = []
        parent_map = {start: None}
        g_score = {start: 0}
        visitados_set = set()
        
        while open_set:
            f, g, current = heapq.heappop(open_set)
            
            if current in visitados_set:
                continue
            visitados_set.add(current)
            visitados_ordem.append(current)
            
            if current == goal:
                break
                
            cx, cy = current
            direcoes = [(1, 0), (-1, 0), (0, 1), (0, -1)]
            for dx, dy in direcoes:
                nx, ny = cx + dx, cy + dy
                if not self.in_bounds(nx, ny):
                    continue
                if frozenset({(cx, cy), (nx, ny)}) not in self.paredes_removidas:
                    continue
                    
                new_g = g + 1
                if new_g < g_score.get((nx, ny), float('inf')):
                    g_score[(nx, ny)] = new_g
                    parent_map[(nx, ny)] = current
                    f_score = new_g + self._distancia_manhattan((nx, ny), goal)
                    heapq.heappush(open_set, (f_score, new_g, (nx, ny)))
                    
        caminho = []
        if goal in parent_map:
            curr = goal
            while curr is not None:
                caminho.append(curr)
                curr = parent_map[curr]
            caminho.reverse()
            
        t_end = time.perf_counter()
        exec_time_ms = (t_end - t_start) * 1000.0
        return caminho, visitados_ordem, parent_map, exec_time_ms

    def q_learning_solver_detalhado(self, start, goal, q_table=None):
        import time
        t_start = time.perf_counter()
        
        treinou = False
        if q_table is None or len(q_table) == 0:
            q_table = self.treinar_q_learning()
            treinou = True
            
        visitados_ordem = []
        curr = start
        visitados_ordem.append(curr)
        
        direcoes = {
            0: (0, -1), # UP
            1: (0, 1),  # DOWN
            2: (-1, 0), # LEFT
            3: (1, 0)   # RIGHT
        }
        
        max_steps = 300
        step = 0
        eps = 0.2 if treinou else 0.0
        
        while curr != goal and step < max_steps:
            q_vals = q_table.get(curr, [0.0, 0.0, 0.0, 0.0])
            if random.random() < eps:
                action = random.randint(0, 3)
            else:
                max_q = max(q_vals)
                best_actions = [a for a, q in enumerate(q_vals) if q == max_q]
                action = random.choice(best_actions)
                
            dx, dy = direcoes[action]
            next_state = (curr[0] + dx, curr[1] + dy)
            
            if self.in_bounds(next_state[0], next_state[1]):
                if frozenset({curr, next_state}) in self.paredes_removidas:
                    curr = next_state
                visitados_ordem.append(next_state)
            step += 1
                
        caminho_final = [start]
        curr = start
        visited_path = {start}
        for _ in range(self.cols * self.rows):
            if curr == goal:
                break
            q_vals = q_table.get(curr, [0.0, 0.0, 0.0, 0.0])
            sorted_actions = sorted(range(4), key=lambda a: q_vals[a], reverse=True)
            moved = False
            for action in sorted_actions:
                dx, dy = direcoes[action]
                next_state = (curr[0] + dx, curr[1] + dy)
                if (self.in_bounds(next_state[0], next_state[1]) and 
                    frozenset({curr, next_state}) in self.paredes_removidas and 
                    next_state not in visited_path):
                    curr = next_state
                    visited_path.add(curr)
                    caminho_final.append(curr)
                    moved = True
                    break
            if not moved:
                break
                
        if curr != goal:
            caminho_final = self.bfs_solver(start, goal)
            
        t_end = time.perf_counter()
        exec_time_ms = (t_end - t_start) * 1000.0
        return caminho_final, visitados_ordem, q_table, exec_time_ms