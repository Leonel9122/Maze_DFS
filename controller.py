import pygame as pg
import sys
from modelo import Labirinto
from view import CidadeView

class SimuladorController:
    def __init__(self):
        self.estado = "MENU"
        self.menu_fase = "TAMANHO"
        self.colunas_custom = 20
        self.linhas_custom = 20
        self.CELL_SIZE = 25
        self.MARGIN = 20
        
        # Inicializa o Labirinto do Colega (20x20)
        self.lab = Labirinto(cols=20, rows=20)
        
        largura = self.lab.cols * self.CELL_SIZE
        altura = self.lab.rows * self.CELL_SIZE
        self.view = CidadeView(largura, altura, self.CELL_SIZE, self.MARGIN)
        
        # Configurações do Agente
        self.agent = (0, 0)
        self.goal = (self.lab.cols - 1, self.lab.rows - 1)
        
        # Variáveis de Movimento Automático
        self.path = []
        self.path_index = 0
        self.moving = False
        self.move_counter = 0
        self.move_delay = 5  # Velocidade do robô (menos = mais rápido)
        
        # Estado e memoria de cada algoritmo
        self.algoritmo_atual = "DFS"
        self.algoritmo_do_mapa_atual = "DFS"
        self.resolucao_atual = "BFS"
        
        self.aprendido_bfs = False
        self.bfs_cache = {}
        
        self.aprendido_astar = False
        self.astar_cache = {}
        
        self.aprendido_qlearning = False
        self.q_table = {}
        self.qlearning_cache = {}


        # Variáveis de Visualização de Busca e Métricas
        self.path_visualizacao = False
        self.solve_step = 0
        self.speed_level = "Normal"
        self.explored_nodes = []
        self.backtrack_nodes = set()
        self.active_path = []
        self.stats = None
        self.parent_map = {}
        self.visitados_ordem = []
        self.caminho_final = []
        self.exec_time_ms = 0.0
        self.visualizacao_completa = False
        self.resolucao_start_pos = (0, 0)


        # Histórico de Labirintos
        self.historico = []
        self.historico_index = -1
        self.salvar_no_historico()

    def salvar_no_historico(self):
        estado = {
            "cols": self.lab.cols,
            "rows": self.lab.rows,
            "paredes_removidas": set(self.lab.paredes_removidas),
            "aprendido_bfs": self.aprendido_bfs,
            "bfs_cache": dict(self.bfs_cache),
            "aprendido_astar": self.aprendido_astar,
            "astar_cache": dict(self.astar_cache),
            "aprendido_qlearning": self.aprendido_qlearning,
            "q_table": dict(self.q_table) if self.q_table else {},
            "qlearning_cache": dict(self.qlearning_cache),
            "agent": self.agent,
            "goal": self.goal,
            "algoritmo": self.algoritmo_do_mapa_atual,
            "resolucao": self.resolucao_atual
        }
        if 0 <= self.historico_index < len(self.historico):
            self.historico[self.historico_index] = estado
        else:
            self.historico.append(estado)
            self.historico_index = len(self.historico) - 1

    def carregar_do_historico(self, index):
        estado = self.historico[index]
        cols = estado.get("cols", 20)
        rows = estado.get("rows", 20)
        self.lab.cols = cols
        self.lab.rows = rows
        self.view.atualizar_tamanho_labirinto(cols, rows)
        
        self.lab.paredes_removidas = set(estado["paredes_removidas"])
        
        self.aprendido_bfs = estado.get("aprendido_bfs", False)
        self.bfs_cache = dict(estado.get("bfs_cache", {}))
        
        self.aprendido_astar = estado.get("aprendido_astar", False)
        self.astar_cache = dict(estado.get("astar_cache", {}))
        
        self.aprendido_qlearning = estado.get("aprendido_qlearning", False)
        self.q_table = dict(estado.get("q_table", {}))
        self.qlearning_cache = dict(estado.get("qlearning_cache", {}))

        
        self.agent = estado["agent"]
        self.goal = estado["goal"]
        self.algoritmo_do_mapa_atual = estado.get("algoritmo", "DFS")
        self.algoritmo_atual = self.algoritmo_do_mapa_atual
        self.resolucao_atual = estado.get("resolucao", "BFS")
        
        self.path = []
        self.moving = False
        
        # Reset visualizacao
        self.path_visualizacao = False
        self.explored_nodes = []
        self.backtrack_nodes = set()
        self.active_path = []
        self.stats = None
        self.visualizacao_completa = False
        
        print(f"\n[HISTORICO] Carregado Mapa #{index + 1} ({self.algoritmo_do_mapa_atual}).")
        print(f"  Memoria BFS: Aprendido = {self.aprendido_bfs}")
        print(f"  Memoria A*: Aprendido = {self.aprendido_astar}")
        print(f"  Memoria Q-Learning: Aprendido = {self.aprendido_qlearning}")

    def anterior_labirinto(self):
        if self.historico_index > 0:
            self.salvar_no_historico()
            self.historico_index -= 1
            self.carregar_do_historico(self.historico_index)

    def seguinte_labirinto(self):
        if self.historico_index < len(self.historico) - 1:
            self.salvar_no_historico()
            self.historico_index += 1
            self.carregar_do_historico(self.historico_index)

    def reiniciar_agente(self):
        self.agent = (0, 0)
        self.path = []
        self.moving = False
        # Reset visualizacao ao repetir
        self.path_visualizacao = False
        self.explored_nodes = []
        self.backtrack_nodes = set()
        self.active_path = []
        self.stats = None
        self.visualizacao_completa = False

    def novo_labirinto(self):
        if self.historico_index >= 0:
            self.salvar_no_historico()

        # Descarta o histórico "futuro"
        self.historico = self.historico[:self.historico_index + 1]

        # Volta ao menu para configurar o tamanho e algoritmos do novo labirinto
        self.estado = "MENU"
        self.menu_fase = "TAMANHO"
        
        # Reset visualizacao
        self.path = []
        self.moving = False
        self.path_visualizacao = False
        self.explored_nodes = []
        self.backtrack_nodes = set()
        self.active_path = []
        self.stats = None
        self.visualizacao_completa = False
        
        print("\n[MENU] Voltando ao menu para configuracao de novo labirinto.")

    def disparar_resolucao(self):
        start_pos = self.agent
        self.resolucao_start_pos = start_pos
        
        # 1. Verifica se já está na memória para a posição atual
        if self.resolucao_atual == "BFS" and self.aprendido_bfs and start_pos in self.bfs_cache:
            caminho, explored, backtracks, stats = self.bfs_cache[start_pos]
            self.caminho_final = caminho
            self.path = caminho
            self.active_path = caminho
            self.explored_nodes = explored
            self.backtrack_nodes = backtracks
            self.stats = dict(stats)
            self.stats["exec_time"] = 0.00  # Marca tempo zero (memória O(1))
            self.visualizacao_completa = True
            self.path_visualizacao = False
            
            if self.path:
                self.path_index = 1 if len(self.path) > 1 else 0
                self.moving = True if len(self.path) > 1 else False
            print(f"\n[MEMORIA] BFS recuperado em O(1) para {start_pos}. Robo segue diretamente!")
            return
            
        elif self.resolucao_atual == "A*" and self.aprendido_astar and start_pos in self.astar_cache:
            caminho, explored, backtracks, stats = self.astar_cache[start_pos]
            self.caminho_final = caminho
            self.path = caminho
            self.active_path = caminho
            self.explored_nodes = explored
            self.backtrack_nodes = backtracks
            self.stats = dict(stats)
            self.stats["exec_time"] = 0.00
            self.visualizacao_completa = True
            self.path_visualizacao = False
            
            if self.path:
                self.path_index = 1 if len(self.path) > 1 else 0
                self.moving = True if len(self.path) > 1 else False
            print(f"\n[MEMORIA] A* recuperado em O(1) para {start_pos}. Robo segue diretamente!")
            return
            
        elif self.resolucao_atual == "Q-Learning" and self.aprendido_qlearning and start_pos in self.qlearning_cache:
            caminho, explored, backtracks, stats = self.qlearning_cache[start_pos]
            self.caminho_final = caminho
            self.path = caminho
            self.active_path = caminho
            self.explored_nodes = explored
            self.backtrack_nodes = backtracks
            self.stats = dict(stats)
            self.stats["exec_time"] = 0.00
            self.visualizacao_completa = True
            self.path_visualizacao = False
            
            if self.path:
                self.path_index = 1 if len(self.path) > 1 else 0
                self.moving = True if len(self.path) > 1 else False
            print(f"\n[MEMORIA] Q-Learning recuperado em O(1) para {start_pos}. Robo segue diretamente!")
            return

        # 2. Primeira execução (não está em cache para esta posição)
        if self.resolucao_atual == "BFS":
            caminho, visitados, parents, time_ms = self.lab.bfs_solver_detalhado(start_pos, self.goal)
            self.caminho_final = caminho
            self.visitados_ordem = visitados
            self.parent_map = parents
            self.exec_time_ms = time_ms
            self.aprendido_bfs = True
            
        elif self.resolucao_atual == "A*":
            caminho, visitados, parents, time_ms = self.lab.a_star_solver_detalhado(start_pos, self.goal)
            self.caminho_final = caminho
            self.visitados_ordem = visitados
            self.parent_map = parents
            self.exec_time_ms = time_ms
            self.aprendido_astar = True
            
        elif self.resolucao_atual == "Q-Learning":
            q_tab_atual = self.q_table if self.aprendido_qlearning else None
            caminho, visitados, q_tab_nova, time_ms = self.lab.q_learning_solver_detalhado(start_pos, self.goal, q_tab_atual)
            self.q_table = q_tab_nova
            self.caminho_final = caminho
            self.visitados_ordem = visitados
            self.parent_map = {}
            self.exec_time_ms = time_ms
            self.aprendido_qlearning = True

        # Inicia a animação de busca
        self.path_visualizacao = True
        self.solve_step = 0
        self.explored_nodes = []
        self.backtrack_nodes = set()
        self.active_path = []
        self.visualizacao_completa = False
        self.moving = False
        self.path = []
        self.move_counter = 0
        
        self.stats = {
            "nodes_visited": 0,
            "path_length": 0,
            "backtracks": 0,
            "exec_time": self.exec_time_ms
        }
        
        print(f"\n[{self.resolucao_atual}] Primeira execucao a partir de {start_pos}: Iniciada animacao de busca.")

    def obter_caminho_ativo(self, visitados_ate_agora):
        caminho = []
        visitados_set = set()
        for node in visitados_ate_agora:
            if not self.lab.in_bounds(node[0], node[1]):
                continue
            if node in visitados_set:
                while caminho and caminho[-1] != node:
                    removed = caminho.pop()
                    if removed in visitados_set:
                        visitados_set.remove(removed)
            else:
                caminho.append(node)
                visitados_set.add(node)
        return caminho

    def executar(self):
        clock = pg.time.Clock()
        
        while True:
            if self.estado == "MENU":
                if self.menu_fase == "TAMANHO":
                    self.view.desenhar_menu(self.menu_fase, self.colunas_custom, self.linhas_custom)
                else:
                    self.view.desenhar_menu(self.menu_fase)
                for evento in pg.event.get():
                    if evento.type == pg.QUIT:
                        pg.quit()
                        sys.exit()
                        
                    elif evento.type == pg.MOUSEBUTTONDOWN and evento.button == 1:
                        pos = pg.mouse.get_pos()
                        if self.menu_fase == "TAMANHO":
                            ret_size = self.view.obter_clique_menu_tamanho(pos)
                            if ret_size is not None:
                                cmd, val = ret_size
                                if cmd == "preset":
                                    self.colunas_custom = val
                                    self.linhas_custom = val
                                elif cmd == "col_minus":
                                    self.colunas_custom = max(5, self.colunas_custom - 1)
                                elif cmd == "col_plus":
                                    self.colunas_custom = min(40, self.colunas_custom + 1)
                                elif cmd == "row_minus":
                                    self.linhas_custom = max(5, self.linhas_custom - 1)
                                elif cmd == "row_plus":
                                    self.linhas_custom = min(40, self.linhas_custom + 1)
                                elif cmd == "confirm":
                                    self.menu_fase = "GERACAO"
                                    print(f"\n[MENU] Tamanho confirmado: {self.colunas_custom} x {self.linhas_custom}")
                        elif self.menu_fase == "GERACAO":
                            algo = self.view.obter_clique_menu_geracao(pos)
                            if algo is not None:
                                self.algoritmo_atual = algo
                                self.menu_fase = "RESOLUCAO"
                                print(f"\n[MENU] Geracao selecionada: {self.algoritmo_atual}")
                        else: # RESOLUCAO
                            res = self.view.obter_clique_menu_resolucao(pos)
                            if res is not None:
                                self.resolucao_atual = res
                                self.lab = Labirinto(cols=self.colunas_custom, rows=self.linhas_custom)
                                self.view.atualizar_tamanho_labirinto(self.colunas_custom, self.linhas_custom)
                                self.lab.gerar_labirinto(self.algoritmo_atual)
                                self.agent = (0, 0)
                                self.goal = (self.colunas_custom - 1, self.linhas_custom - 1)
                                
                                self.aprendido_bfs = False
                                self.bfs_cache = {}
                                self.aprendido_astar = False
                                self.astar_cache = {}
                                self.aprendido_qlearning = False
                                self.q_table = {}
                                self.qlearning_cache = {}
                                self.algoritmo_do_mapa_atual = self.algoritmo_atual
                                
                                self.historico_index = -1
                                self.salvar_no_historico()
                                self.estado = "JOGO"
                                print(f"\n[MENU] Resolucao selecionada: {self.resolucao_atual}")
                                print("[MENU] Iniciando simulacao...")
                            
                    elif evento.type == pg.KEYDOWN:
                        if self.menu_fase == "TAMANHO":
                            if evento.key in (pg.K_1, pg.K_KP1):
                                self.colunas_custom = 10
                                self.linhas_custom = 10
                            elif evento.key in (pg.K_2, pg.K_KP2):
                                self.colunas_custom = 20
                                self.linhas_custom = 20
                            elif evento.key in (pg.K_3, pg.K_KP3):
                                self.colunas_custom = 30
                                self.linhas_custom = 30
                            elif evento.key == pg.K_LEFT:
                                self.colunas_custom = max(5, self.colunas_custom - 1)
                            elif evento.key == pg.K_RIGHT:
                                self.colunas_custom = min(40, self.colunas_custom + 1)
                            elif evento.key == pg.K_DOWN:
                                self.linhas_custom = max(5, self.linhas_custom - 1)
                            elif evento.key == pg.K_UP:
                                self.linhas_custom = min(40, self.linhas_custom + 1)
                            elif evento.key in (pg.K_RETURN, pg.K_KP_ENTER, pg.K_SPACE):
                                self.menu_fase = "GERACAO"
                                print(f"\n[MENU] Tamanho confirmado: {self.colunas_custom} x {self.linhas_custom}")
                        elif self.menu_fase == "GERACAO":
                            algo = None
                            if evento.key in (pg.K_1, pg.K_KP1):          algo = "DFS"
                            elif evento.key in (pg.K_2, pg.K_KP2):        algo = "Prim"
                            elif evento.key in (pg.K_3, pg.K_KP3):        algo = "Kruskal"
                            elif evento.key in (pg.K_4, pg.K_KP4):        algo = "Eller"
                            elif evento.key in (pg.K_5, pg.K_KP5):        algo = "Div. Recursiva"
                            
                            if algo is not None:
                                self.algoritmo_atual = algo
                                self.menu_fase = "RESOLUCAO"
                                print(f"\n[MENU] Geracao selecionada: {self.algoritmo_atual}")
                        else: # RESOLUCAO
                            res = None
                            if evento.key in (pg.K_1, pg.K_KP1):          res = "BFS"
                            elif evento.key in (pg.K_2, pg.K_KP2):        res = "A*"
                            elif evento.key in (pg.K_3, pg.K_KP3):        res = "Q-Learning"
                            
                            if res is not None:
                                self.resolucao_atual = res
                                self.lab = Labirinto(cols=self.colunas_custom, rows=self.linhas_custom)
                                self.view.atualizar_tamanho_labirinto(self.colunas_custom, self.linhas_custom)
                                self.lab.gerar_labirinto(self.algoritmo_atual)
                                self.agent = (0, 0)
                                self.goal = (self.colunas_custom - 1, self.linhas_custom - 1)
                                
                                self.aprendido_bfs = False
                                self.bfs_cache = {}
                                self.aprendido_astar = False
                                self.astar_cache = {}
                                self.aprendido_qlearning = False
                                self.q_table = {}
                                self.qlearning_cache = {}
                                self.algoritmo_do_mapa_atual = self.algoritmo_atual
                                
                                self.historico_index = -1
                                self.salvar_no_historico()
                                self.estado = "JOGO"
                                print(f"\n[MENU] Resolucao selecionada: {self.resolucao_atual}")
                                print("[MENU] Iniciando simulacao...")

            elif self.estado == "JOGO":
                info_hist = f"[{self.historico_index + 1}/{len(self.historico)}]"
                
                is_learned = False
                if self.resolucao_atual == "BFS":
                    is_learned = self.aprendido_bfs and (self.agent in self.bfs_cache)
                elif self.resolucao_atual == "A*":
                    is_learned = self.aprendido_astar and (self.agent in self.astar_cache)
                elif self.resolucao_atual == "Q-Learning":
                    is_learned = self.aprendido_qlearning and (self.agent in self.qlearning_cache)

                # ── ANIMAÇÃO DA BUSCA EM TEMPO REAL ───────────────────────────
                if self.path_visualizacao:
                    passos_a_dar = 1
                    executar_passo = False
                    
                    if self.speed_level == "Lento":
                        self.move_counter += 1
                        if self.move_counter >= 15:
                            self.move_counter = 0
                            executar_passo = True
                    elif self.speed_level == "Normal":
                        self.move_counter += 1
                        if self.move_counter >= 3:
                            self.move_counter = 0
                            executar_passo = True
                    elif self.speed_level == "Rapido":
                        executar_passo = True
                        passos_a_dar = 1
                    elif self.speed_level == "Turbo":
                        executar_passo = True
                        passos_a_dar = 5
                        
                    if executar_passo:
                        for _ in range(passos_a_dar):
                            if self.solve_step < len(self.visitados_ordem):
                                curr_step_node = self.visitados_ordem[self.solve_step]
                                self.solve_step += 1
                                
                                if curr_step_node not in self.explored_nodes:
                                    self.explored_nodes.append(curr_step_node)
                                    
                                if self.resolucao_atual in ("BFS", "A*"):
                                    self.active_path = []
                                    c = curr_step_node
                                    while c is not None:
                                        self.active_path.append(c)
                                        c = self.parent_map.get(c)
                                    self.active_path.reverse()
                                    
                                    caminho_ativo_set = set(self.active_path)
                                    self.backtrack_nodes = set(self.explored_nodes) - caminho_ativo_set
                                else:
                                    self.active_path = self.obter_caminho_ativo(self.explored_nodes)
                                    self.backtrack_nodes = set(self.explored_nodes) - set(self.active_path)
                                    
                                self.stats["nodes_visited"] = len(self.explored_nodes)
                                self.stats["path_length"] = len(self.active_path)
                                self.stats["backtracks"] = len(self.backtrack_nodes)
                            else:
                                self.path_visualizacao = False
                                self.visualizacao_completa = True
                                
                                self.path = self.caminho_final
                                self.active_path = self.caminho_final
                                self.backtrack_nodes = set(self.explored_nodes) - set(self.caminho_final)
                                
                                self.stats["nodes_visited"] = len(self.explored_nodes)
                                self.stats["path_length"] = len(self.caminho_final)
                                self.stats["backtracks"] = len(self.backtrack_nodes)
                                self.stats["exec_time"] = self.exec_time_ms
                                
                                # Salva na memória cache apropriada para que ao repetir ou consultar de novo seja instantâneo
                                if self.resolucao_atual == "BFS":
                                    self.aprendido_bfs = True
                                    tabela_rotas = self.lab.mapear_todos_os_caminhos(self.goal)
                                    for cell, caminho_cell in tabela_rotas.items():
                                        self.bfs_cache[cell] = (
                                            caminho_cell,
                                            list(self.explored_nodes),
                                            set(self.backtrack_nodes),
                                            {
                                                "nodes_visited": len(self.explored_nodes),
                                                "path_length": len(caminho_cell),
                                                "backtracks": len(self.backtrack_nodes),
                                                "exec_time": 0.0
                                            }
                                        )
                                elif self.resolucao_atual == "A*":
                                    self.aprendido_astar = True
                                    self.astar_cache[self.resolucao_start_pos] = (
                                        self.caminho_final,
                                        list(self.explored_nodes),
                                        set(self.backtrack_nodes),
                                        dict(self.stats)
                                    )
                                elif self.resolucao_atual == "Q-Learning":
                                    self.aprendido_qlearning = True
                                    self.qlearning_cache[self.resolucao_start_pos] = (
                                        self.caminho_final,
                                        list(self.explored_nodes),
                                        set(self.backtrack_nodes),
                                        dict(self.stats)
                                    )

                                if self.path:
                                    self.path_index = 1 if len(self.path) > 1 else 0
                                    self.moving = True if len(self.path) > 1 else False
                                break

                # Define o texto da barra inferior
                if self.path_visualizacao:
                    txt = f"{info_hist} Explorando labirinto ({self.resolucao_atual})..."
                elif self.agent == self.goal:
                    txt = f"{info_hist} Chegou ao destino! [T]: Repetir | [R]: Novo | [P]/[N]: Historico"
                elif self.moving:
                    txt = f"{info_hist} Navegando pelo caminho calculado ({self.resolucao_atual})..."
                else:
                    if is_learned and self.visualizacao_completa:
                        txt = f"{info_hist} Memoria ({self.resolucao_atual}) Ativa! [ESPAGO]: Resolver novamente | [T]: Repetir"
                    else:
                        txt = f"{info_hist} [ESPAGO]: Resolver/Aprender ({self.resolucao_atual}) | [T]: Repetir | [R]: Novo"

                self.view.desenhar_simulacao(
                    self.lab, self.agent, self.goal, self.path, txt, 
                    self.historico, self.historico_index, self.algoritmo_atual, self.resolucao_atual,
                    explored_nodes=self.explored_nodes,
                    backtrack_nodes=self.backtrack_nodes,
                    active_path=self.active_path,
                    stats=self.stats,
                    speed_level=self.speed_level
                )
                
                # Movimento automático frame a frame
                if self.moving and self.path and not self.path_visualizacao:
                    self.move_counter += 1
                    if self.move_counter >= self.move_delay:
                        self.move_counter = 0
                        if self.path_index < len(self.path):
                            self.agent = self.path[self.path_index]
                            self.path_index += 1
                        else:
                            self.moving = False
                            self.path = []

                # Captura de Eventos
                for evento in pg.event.get():
                    if evento.type == pg.QUIT:
                        pg.quit()
                        sys.exit()
                        
                    elif evento.type == pg.MOUSEBUTTONDOWN and evento.button == 1:
                        # Clique esquerdo na sidebar
                        pos = pg.mouse.get_pos()
                        ret = self.view.obter_index_clicado(pos, len(self.historico))
                        if ret is not None and not self.moving and not self.path_visualizacao:
                            tipo, valor = ret
                            if tipo == "algo":
                                self.algoritmo_atual = valor
                                print(f"\n[ALGORITMO] Selecionado: {self.algoritmo_atual} para o proximo labirinto.")
                            elif tipo == "resolucao":
                                self.resolucao_atual = valor
                                self.path = []
                                self.explored_nodes = []
                                self.backtrack_nodes = set()
                                self.active_path = []
                                self.stats = None
                                self.visualizacao_completa = False
                                print(f"\n[RESOLUCAO] Selecionada: {self.resolucao_atual}")
                            elif tipo == "velocidade":
                                self.speed_level = valor
                                print(f"\n[VELOCIDADE] Alterada para: {self.speed_level}")
                            elif tipo == "mapa" and valor != self.historico_index:
                                self.salvar_no_historico()
                                self.historico_index = valor
                                self.carregar_do_historico(valor)
                        
                    elif evento.type == pg.KEYDOWN:
                        if evento.key == pg.K_r and not self.path_visualizacao:
                            self.novo_labirinto()
                        elif evento.key == pg.K_SPACE and not self.moving and not self.path_visualizacao:
                            self.disparar_resolucao()
                        elif evento.key == pg.K_p and not self.moving and not self.path_visualizacao:
                            self.anterior_labirinto()
                        elif evento.key == pg.K_n and not self.moving and not self.path_visualizacao:
                            self.seguinte_labirinto()
                        elif evento.key == pg.K_t and not self.moving and not self.path_visualizacao:
                            self.reiniciar_agente()
                        
                        # Controlo Manual (Setas)
                        elif not self.moving and not self.path_visualizacao:
                            dx, dy = 0, 0
                            if evento.key == pg.K_UP:    dx, dy = 0, -1
                            if evento.key == pg.K_DOWN:  dx, dy = 0, 1
                            if evento.key == pg.K_LEFT:  dx, dy = -1, 0
                            if evento.key == pg.K_RIGHT: dx, dy = 1, 0
                            
                            if dx != 0 or dy != 0:
                                nx, ny = self.agent[0] + dx, self.agent[1] + dy
                                if self.lab.in_bounds(nx, ny) and frozenset({self.agent, (nx, ny)}) in self.lab.paredes_removidas:
                                    self.agent = (nx, ny)
                                    self.path = [] # Apaga rastro antigo se mover manualmente
                                    self.explored_nodes = []
                                    self.backtrack_nodes = set()
                                    self.active_path = []
                                    self.stats = None
                                    self.visualizacao_completa = False
            clock.tick(60)