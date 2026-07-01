import pygame as pg

# ── Paleta Minimalista / Dark Mode ───────────────────────────────────────────
COR_ASFALTO         = (24, 25, 30)       # Tom escuro do asfalto
COR_PASSEIO         = (35, 37, 45)       # Calçada escura
COR_FUNDO_CIDADE    = (15, 16, 20)       # Fundo externo ao labirinto
COR_OBSTACULO       = (64, 74, 94)       # Barreira de parede moderna (Slate-600)
COR_OBSTACULO_BORDA  = (100, 116, 139)   # Borda da barreira (Slate-400)
COR_CARRO           = (239, 68, 68)      # Vermelho/Coral vibrante para o agente
COR_META            = (16, 185, 129)     # Verde esmeralda para a meta
COR_CAMINHO         = (6, 182, 212, 160) # Ciano para o caminho ativo/final
COR_EXPLORADO       = (99, 102, 241, 100) # Indigo semi-transparente para visitados
COR_BACKTRACK       = (244, 63, 94, 120)  # Rosa/Vermelho para backtracking
COR_RODAPE_BG       = (15, 16, 20)

COR_RODAPE_TXT      = (148, 163, 184)
COR_TITULO_TXT      = (248, 250, 252)
COR_TITULO_BG       = (15, 16, 20)

ECRÃ_ALVO    = 700   # largura alvo da janela em píxeis
ECRÃ_ALTO   = 700   # altura alvo (sem rodapé)
RODAPE_H    = 64
PASSEIO_W   = 6     # Espessura da calçada/barreira
SIDEBAR_W   = 220   # Largura da barra lateral de histórico (expandida ligeiramente)

class CidadeView:
    def __init__(self, largura, altura, tamanho_celula, margin=20):
        pg.init()

        # Zoom automático (considerando a área do grid apenas)
        cols = largura  // tamanho_celula
        rows = altura   // tamanho_celula
        cs_auto = min(
            (ECRÃ_ALVO - margin * 2) // max(cols, 1),
            (ECRÃ_ALTO - margin * 2) // max(rows, 1),
        )
        self.cs = max(tamanho_celula, cs_auto)

        self.m       = margin
        self.largura = self.cs * cols
        self.altura  = self.cs * rows

        # Janela expandida com o SIDEBAR_W
        self.ecra = pg.display.set_mode(
            (self.largura + margin * 2 + SIDEBAR_W, self.altura + margin * 2 + RODAPE_H)
        )
        pg.display.set_caption("SARLAB · Cidade Autónoma")
        self._fonte      = pg.font.SysFont("Segoe UI", 15, bold=True)
        self._fonte_gr   = pg.font.SysFont("Segoe UI", 38, bold=True)
        self._fonte_sub  = pg.font.SysFont("Segoe UI", 20)
        self._fonte_hud  = pg.font.SysFont("Consolas", 14)
        self._fonte_mapa = pg.font.SysFont("Segoe UI", 12)

        # Superfície com alpha para o caminho (tamanho completo)
        self._caminho_surf = pg.Surface(
            (self.largura + margin * 2 + SIDEBAR_W, self.altura + margin * 2 + RODAPE_H),
            pg.SRCALPHA
        )

    def atualizar_tamanho_labirinto(self, cols, rows):
        margin = self.m
        tamanho_celula = 25
        cs_auto = min(
            (ECRÃ_ALVO - margin * 2) // max(cols, 1),
            (ECRÃ_ALTO - margin * 2) // max(rows, 1),
        )
        self.cs = max(tamanho_celula, cs_auto)
        self.largura = self.cs * cols
        self.altura  = self.cs * rows
        
        self.ecra = pg.display.set_mode(
            (self.largura + margin * 2 + SIDEBAR_W, self.altura + margin * 2 + RODAPE_H)
        )
        self._caminho_surf = pg.Surface(
            (self.largura + margin * 2 + SIDEBAR_W, self.altura + margin * 2 + RODAPE_H),
            pg.SRCALPHA
        )

    def desenhar_menu(self, fase="GERACAO", cols_input=20, rows_input=20):
        # Grade decorativa sutil cobrindo a tela toda
        for i in range(0, self.ecra.get_width(), self.cs):
            pg.draw.line(self.ecra, (25, 27, 35), (i, 0), (i, self.ecra.get_height()), 1)
        for j in range(0, self.ecra.get_height(), self.cs):
            pg.draw.line(self.ecra, (25, 27, 35), (0, j), (self.ecra.get_width(), j), 1)

        # Painel central
        w, h = 520, 380
        px = self.ecra.get_width() // 2 - w // 2
        py = self.ecra.get_height() // 2 - h // 2 - 20
        pg.draw.rect(self.ecra, (24, 25, 30), (px, py, w, h), border_radius=14)
        pg.draw.rect(self.ecra, COR_OBSTACULO, (px, py, w, h), 2, border_radius=14)

        titulo = self._fonte_gr.render("SARLAB", True, COR_TITULO_TXT)
        self.ecra.blit(titulo, (self.ecra.get_width() // 2 - titulo.get_width()//2, py + 20))

        if fase == "TAMANHO":
            sub = self._fonte.render("Escolha o tamanho do labirinto:", True, (148, 163, 184))
            self.ecra.blit(sub, (self.ecra.get_width() // 2 - sub.get_width()//2, py + 75))

            # Presets
            presets = [("Pequeno", 10), ("Medio", 20), ("Grande", 30)]
            y_presets = py + 110
            bw_preset = 130
            bh_preset = 40
            spacing_preset = 25
            
            for i, (nome, tam) in enumerate(presets):
                bx = px + 40 + i * (bw_preset + spacing_preset)
                btn_rect = pg.Rect(bx, y_presets, bw_preset, bh_preset)
                
                is_selected = (cols_input == tam and rows_input == tam)
                bg_color = (6, 182, 212) if is_selected else (30, 41, 59)
                lbl_color = (15, 16, 20) if is_selected else COR_TITULO_TXT
                
                pg.draw.rect(self.ecra, bg_color, btn_rect, border_radius=6)
                pg.draw.rect(self.ecra, (51, 65, 85), btn_rect, 1, border_radius=6)
                
                lbl1 = self._fonte.render(nome, True, lbl_color)
                lbl2 = self._fonte_hud.render(f"{tam} x {tam}", True, lbl_color)
                self.ecra.blit(lbl1, (bx + (bw_preset - lbl1.get_width()) // 2, y_presets + 4))
                self.ecra.blit(lbl2, (bx + (bw_preset - lbl2.get_width()) // 2, y_presets + 20))

            # Custom sizing row
            y_custom = py + 185
            custom_lbl = self._fonte.render("Ou ajuste o tamanho personalizado:", True, (148, 163, 184))
            self.ecra.blit(custom_lbl, (self.ecra.get_width() // 2 - custom_lbl.get_width()//2, y_custom))
            
            # Colunas
            lbl_cols = self._fonte.render("Colunas:", True, COR_TITULO_TXT)
            self.ecra.blit(lbl_cols, (px + 60, y_custom + 35))
            
            btn_col_minus = pg.Rect(px + 140, y_custom + 30, 30, 30)
            pg.draw.rect(self.ecra, (30, 41, 59), btn_col_minus, border_radius=4)
            pg.draw.rect(self.ecra, (51, 65, 85), btn_col_minus, 1, border_radius=4)
            lbl_minus = self._fonte.render("-", True, COR_TITULO_TXT)
            self.ecra.blit(lbl_minus, (px + 140 + (30 - lbl_minus.get_width()) // 2, y_custom + 30 + (30 - lbl_minus.get_height()) // 2))
            
            val_col = self._fonte_sub.render(str(cols_input), True, COR_META)
            self.ecra.blit(val_col, (px + 185 - val_col.get_width() // 2, y_custom + 32))
            
            btn_col_plus = pg.Rect(px + 210, y_custom + 30, 30, 30)
            pg.draw.rect(self.ecra, (30, 41, 59), btn_col_plus, border_radius=4)
            pg.draw.rect(self.ecra, (51, 65, 85), btn_col_plus, 1, border_radius=4)
            lbl_plus = self._fonte.render("+", True, COR_TITULO_TXT)
            self.ecra.blit(lbl_plus, (px + 210 + (30 - lbl_plus.get_width()) // 2, y_custom + 30 + (30 - lbl_plus.get_height()) // 2))
            
            # Linhas
            lbl_rows = self._fonte.render("Linhas:", True, COR_TITULO_TXT)
            self.ecra.blit(lbl_rows, (px + 280, y_custom + 35))
            
            btn_row_minus = pg.Rect(px + 350, y_custom + 30, 30, 30)
            pg.draw.rect(self.ecra, (30, 41, 59), btn_row_minus, border_radius=4)
            pg.draw.rect(self.ecra, (51, 65, 85), btn_row_minus, 1, border_radius=4)
            self.ecra.blit(lbl_minus, (px + 350 + (30 - lbl_minus.get_width()) // 2, y_custom + 30 + (30 - lbl_minus.get_height()) // 2))
            
            val_row = self._fonte_sub.render(str(rows_input), True, COR_META)
            self.ecra.blit(val_row, (px + 395 - val_row.get_width() // 2, y_custom + 32))
            
            btn_row_plus = pg.Rect(px + 420, y_custom + 30, 30, 30)
            pg.draw.rect(self.ecra, (30, 41, 59), btn_row_plus, border_radius=4)
            pg.draw.rect(self.ecra, (51, 65, 85), btn_row_plus, 1, border_radius=4)
            self.ecra.blit(lbl_plus, (px + 420 + (30 - lbl_plus.get_width()) // 2, y_custom + 30 + (30 - lbl_plus.get_height()) // 2))

            # Confirm button
            btn_confirm = pg.Rect(px + 60, py + 280, 400, 45)
            pg.draw.rect(self.ecra, (16, 185, 129), btn_confirm, border_radius=6)
            pg.draw.rect(self.ecra, (255, 255, 255), btn_confirm, 1, border_radius=6)
            
            lbl_confirm = self._fonte_sub.render("Confirmar & Continuar", True, (15, 16, 20))
            self.ecra.blit(lbl_confirm, (px + 60 + (400 - lbl_confirm.get_width()) // 2, py + 280 + (45 - lbl_confirm.get_height()) // 2))
            
            info = self._fonte_hud.render("Clique nos botoes ou use as setas/ENTER para configurar", True, COR_RODAPE_TXT)
            self.ecra.blit(info, (self.ecra.get_width() // 2 - info.get_width()//2, py + 345))

        elif fase == "GERACAO":
            sub = self._fonte.render("Escolha o algoritmo de geracao de labirinto:", True, (148, 163, 184))
            self.ecra.blit(sub, (self.ecra.get_width() // 2 - sub.get_width()//2, py + 75))

            # Desenhar os 5 botões de algoritmos
            algoritmos = ["DFS", "Prim", "Kruskal", "Eller", "Div. Recursiva"]
            y_start = py + 110
            item_h = 35
            spacing = 42
            
            for i, algo in enumerate(algoritmos):
                by = y_start + i * spacing
                bx = px + 60
                bw = 400
                
                btn_rect = pg.Rect(bx, by, bw, item_h)
                pg.draw.rect(self.ecra, (30, 41, 59), btn_rect, border_radius=6)
                pg.draw.rect(self.ecra, (51, 65, 85), btn_rect, 1, border_radius=6)
                
                lbl = self._fonte_hud.render(f"[{i+1}]  {algo}", True, COR_TITULO_TXT)
                self.ecra.blit(lbl, (bx + 15, by + 9))

            info = self._fonte_hud.render("Pressione [1-5] ou clique num botao para escolher", True, COR_META)
            self.ecra.blit(info, (self.ecra.get_width() // 2 - info.get_width()//2, py + 335))
        else: # RESOLUCAO
            sub = self._fonte.render("Escolha o algoritmo de resolucao:", True, (148, 163, 184))
            self.ecra.blit(sub, (self.ecra.get_width() // 2 - sub.get_width()//2, py + 75))

            # Desenhar os 3 botões de algoritmos de resolução
            resolucoes = ["BFS (Busca em Largura)", "A* (Estrela)", "Q-Learning (Aprendizado por Reforco)"]
            y_start = py + 130
            item_h = 40
            spacing = 55
            
            for i, res in enumerate(resolucoes):
                by = y_start + i * spacing
                bx = px + 60
                bw = 400
                
                btn_rect = pg.Rect(bx, by, bw, item_h)
                pg.draw.rect(self.ecra, (30, 41, 59), btn_rect, border_radius=6)
                pg.draw.rect(self.ecra, (51, 65, 85), btn_rect, 1, border_radius=6)
                
                lbl = self._fonte_hud.render(f"[{i+1}]  {res}", True, COR_TITULO_TXT)
                self.ecra.blit(lbl, (bx + 15, by + 12))

            info = self._fonte_hud.render("Pressione [1-3] ou clique num botao para iniciar", True, COR_META)
            self.ecra.blit(info, (self.ecra.get_width() // 2 - info.get_width()//2, py + 335))

        pg.display.flip()

    def obter_clique_menu_geracao(self, pos):
        """Verifica se o clique no menu inicial foi em algum botão de geração."""
        mx, my = pos
        w, h = 520, 380
        px = self.ecra.get_width() // 2 - w // 2
        py = self.ecra.get_height() // 2 - h // 2 - 20
        
        y_start = py + 110
        item_h = 35
        spacing = 42
        algoritmos = ["DFS", "Prim", "Kruskal", "Eller", "Div. Recursiva"]
        
        for i, algo in enumerate(algoritmos):
            by = y_start + i * spacing
            bx = px + 60
            bw = 400
            if bx <= mx <= bx + bw and by <= my <= by + item_h:
                return algo
        return None

    def obter_clique_menu_resolucao(self, pos):
        """Verifica se o clique no menu inicial foi em algum botão de resolução."""
        mx, my = pos
        w, h = 520, 380
        px = self.ecra.get_width() // 2 - w // 2
        py = self.ecra.get_height() // 2 - h // 2 - 20
        
        y_start = py + 130
        item_h = 40
        spacing = 55
        resolucoes = ["BFS", "A*", "Q-Learning"]
        
        for i, res in enumerate(resolucoes):
            by = y_start + i * spacing
            bx = px + 60
            bw = 400
            if bx <= mx <= bx + bw and by <= my <= by + item_h:
                return res
        return None

    def obter_clique_menu_tamanho(self, pos):
        """Verifica se o clique no menu de tamanho foi em algum controlo."""
        mx, my = pos
        w, h = 520, 380
        px = self.ecra.get_width() // 2 - w // 2
        py = self.ecra.get_height() // 2 - h // 2 - 20
        
        # 1. Presets
        y_presets = py + 110
        bw_preset = 130
        bh_preset = 40
        spacing_preset = 25
        presets = [("Pequeno", 10), ("Medio", 20), ("Grande", 30)]
        for i, (nome, tam) in enumerate(presets):
            bx = px + 40 + i * (bw_preset + spacing_preset)
            if bx <= mx <= bx + bw_preset and y_presets <= my <= y_presets + bh_preset:
                return ("preset", tam)
                
        # 2. Controlos Customizados
        y_custom = py + 185
        # Col_minus: px + 140, y_custom + 30, tamanho 30x30
        if px + 140 <= mx <= px + 170 and y_custom + 30 <= my <= y_custom + 60:
            return ("col_minus", None)
        # Col_plus: px + 210, y_custom + 30, tamanho 30x30
        if px + 210 <= mx <= px + 240 and y_custom + 30 <= my <= y_custom + 60:
            return ("col_plus", None)
        # Row_minus: px + 350, y_custom + 30, tamanho 30x30
        if px + 350 <= mx <= px + 380 and y_custom + 30 <= my <= y_custom + 60:
            return ("row_minus", None)
        # Row_plus: px + 420, y_custom + 30, tamanho 30x30
        if px + 420 <= mx <= px + 450 and y_custom + 30 <= my <= y_custom + 60:
            return ("row_plus", None)
            
        # 3. Botão Confirmar: px + 60, py + 280, 400x45
        if px + 60 <= mx <= px + 460 and py + 280 <= my <= py + 325:
            return ("confirm", None)
            
        return None

    def desenhar_simulacao(self, lab, agent, goal, path, estado_texto, historico, historico_index, algoritmo_atual, resolucao_atual,
                           explored_nodes=None, backtrack_nodes=None, active_path=None, stats=None, speed_level="Normal"):
        self.ecra.fill(COR_FUNDO_CIDADE)
        m  = self.m
        cs = self.cs

        # 1. Asfalto base contínuo (as estradas)
        for x in range(lab.cols):
            for y in range(lab.rows):
                rx = m + x * cs
                ry = m + y * cs
                pg.draw.rect(self.ecra, COR_ASFALTO, (rx, ry, cs, cs))

        # 2. Barreiras (calçadas e obstáculos) apenas nas paredes
        for x in range(lab.cols):
            for y in range(lab.rows):
                rx = m + x * cs
                ry = m + y * cs

                top_wall    = (y == 0) or (frozenset({(x,y),(x,y-1)}) not in lab.paredes_removidas)
                left_wall   = (x == 0) or (frozenset({(x,y),(x-1,y)}) not in lab.paredes_removidas)
                right_wall  = (x == lab.cols-1) or (frozenset({(x,y),(x+1,y)}) not in lab.paredes_removidas)
                bottom_wall = (y == lab.rows-1) or (frozenset({(x,y),(x,y+1)}) not in lab.paredes_removidas)

                if top_wall:
                    self._desenhar_obstaculo(rx, ry, "top")
                if left_wall:
                    self._desenhar_obstaculo(rx, ry, "left")
                if right_wall:
                    self._desenhar_obstaculo(rx, ry, "right")
                if bottom_wall:
                    self._desenhar_obstaculo(rx, ry, "bottom")

        # 3. Rota e Footprint de busca (sombra ciano/indigo/rosa translúcida sobre o asfalto)
        self._caminho_surf.fill((0, 0, 0, 0))
        
        # Desenha nós visitados (Footprint)
        if explored_nodes:
            for cell in explored_nodes:
                if lab.in_bounds(cell[0], cell[1]):
                    rx = m + cell[0] * cs + 2
                    ry = m + cell[1] * cs + 2
                    w  = cs - 4
                    pg.draw.rect(self._caminho_surf, COR_EXPLORADO, (rx, ry, w, w), border_radius=4)
                    
        # Desenha nós de retrocesso (Backtracking)
        if backtrack_nodes:
            for cell in backtrack_nodes:
                if lab.in_bounds(cell[0], cell[1]):
                    rx = m + cell[0] * cs + 2
                    ry = m + cell[1] * cs + 2
                    w  = cs - 4
                    pg.draw.rect(self._caminho_surf, COR_BACKTRACK, (rx, ry, w, w), border_radius=4)

        # Desenha caminho ativo (Ciano)
        path_to_draw = active_path if active_path is not None else path
        if path_to_draw:
            for px_c, py_c in path_to_draw:
                if lab.in_bounds(px_c, py_c):
                    rx = m + px_c * cs + 2
                    ry = m + py_c * cs + 2
                    w  = cs - 4
                    pg.draw.rect(self._caminho_surf, COR_CAMINHO, (rx, ry, w, w), border_radius=4)
                    
        self.ecra.blit(self._caminho_surf, (0, 0))

        # 4. Meta: Losango esmeralda
        self._desenhar_meta(m + goal[0]*cs, m + goal[1]*cs)

        # 5. Carro-Agente
        self._desenhar_carro(m + agent[0]*cs, m + agent[1]*cs)

        # 6. Painel de Métricas (Stats Overlay) no canto superior esquerdo
        if stats:
            card_x = m + 10
            card_y = m + 10
            card_w = 210
            card_h = 100
            
            # Painel com transparência
            stats_bg = pg.Surface((card_w, card_h), pg.SRCALPHA)
            pg.draw.rect(stats_bg, (24, 25, 30, 220), (0, 0, card_w, card_h), border_radius=8)
            pg.draw.rect(stats_bg, COR_OBSTACULO, (0, 0, card_w, card_h), 1, border_radius=8)
            self.ecra.blit(stats_bg, (card_x, card_y))
            
            # Cabeçalho
            t_header = self._fonte_mapa.render("METRICAS DE RESOLUCAO", True, COR_META)
            self.ecra.blit(t_header, (card_x + 10, card_y + 8))
            
            t_visited = self._fonte_hud.render(f"Nos Visitados: {stats.get('nodes_visited', 0)}", True, COR_TITULO_TXT)
            self.ecra.blit(t_visited, (card_x + 10, card_y + 26))
            
            t_path = self._fonte_hud.render(f"Caminho Final: {stats.get('path_length', 0)}", True, COR_TITULO_TXT)
            self.ecra.blit(t_path, (card_x + 10, card_y + 44))
            
            t_back = self._fonte_hud.render(f"Backtracks:    {stats.get('backtracks', 0)}", True, (244, 63, 94))
            self.ecra.blit(t_back, (card_x + 10, card_y + 62))
            
            t_time = self._fonte_hud.render(f"Tempo Exec:    {stats.get('exec_time', 0.0):.2f} ms", True, (6, 182, 212))
            self.ecra.blit(t_time, (card_x + 10, card_y + 80))

        # 7. HUD inferior (cobre o grid e a largura da barra lateral)
        fy = lab.rows * cs + m * 2
        total_w = self.largura + m * 2 + SIDEBAR_W
        pg.draw.rect(self.ecra, COR_RODAPE_BG, (0, fy, total_w, 64))
        pg.draw.line(self.ecra, COR_OBSTACULO, (0, fy), (total_w, fy), 2)
        
        # Indicador visual no HUD
        pg.draw.rect(self.ecra, COR_CARRO, (16, fy+20, 22, 12), border_radius=3)
        txt = self._fonte_hud.render(estado_texto, True, COR_RODAPE_TXT)
        self.ecra.blit(txt, (46, fy + 22))

        # 8. Barra Lateral
        self._desenhar_sidebar(historico, historico_index, algoritmo_atual, resolucao_atual, speed_level)

        pg.display.flip()

    def _desenhar_sidebar(self, historico, historico_index, algoritmo_atual, resolucao_atual, speed_level="Normal"):
        """Renderiza o painel lateral com algoritmos de geracao, resolucao, velocidade e historico de mapas."""
        sidebar_x = self.largura + self.m * 2
        sidebar_h = self.altura + self.m * 2
        
        # Fundo da sidebar
        pg.draw.rect(self.ecra, (18, 19, 24), (sidebar_x, 0, SIDEBAR_W, sidebar_h + 64))
        # Linha vertical divisória
        pg.draw.line(self.ecra, COR_OBSTACULO, (sidebar_x, 0), (sidebar_x, sidebar_h), 2)
        
        # ── 1. SECÇÃO: ALGORITMOS GERAÇÃO ───────────────────────────────────
        titulo_algo = self._fonte.render("ALGORITMOS GERAÇÃO", True, COR_RODAPE_TXT)
        self.ecra.blit(titulo_algo, (sidebar_x + 15, 10))
        
        algoritmos = ["DFS", "Prim", "Kruskal", "Eller", "Div. Recursiva"]
        y_start_algo = 35
        item_h_algo = 20
        spacing_algo = 25
        
        for i, algo in enumerate(algoritmos):
            by = y_start_algo + i * spacing_algo
            bx = sidebar_x + 15
            bw = SIDEBAR_W - 30
            
            is_active = (algo == algoritmo_atual)
            
            if is_active:
                btn_color = (6, 182, 212)     # Cyan vibrante
                text_color = (15, 16, 20)      # Texto escuro para contraste
            else:
                btn_color = (30, 41, 59)      # Slate-800
                text_color = COR_TITULO_TXT
            
            btn_rect = pg.Rect(bx, by, bw, item_h_algo)
            pg.draw.rect(self.ecra, btn_color, btn_rect, border_radius=4)
            pg.draw.rect(self.ecra, (51, 65, 85), btn_rect, 1, border_radius=4)
            
            lbl = self._fonte_hud.render(algo, True, text_color)
            self.ecra.blit(lbl, (bx + 12, by + 2))

        # Divisor horizontal
        pg.draw.line(self.ecra, (30, 41, 59), (sidebar_x + 15, 165), (sidebar_x + SIDEBAR_W - 15, 165), 1)

        # ── 2. SECÇÃO: ALGORITMOS RESOLUÇÃO ──────────────────────────────────
        titulo_res = self._fonte.render("ALGORITMOS RESOLUÇÃO", True, COR_RODAPE_TXT)
        self.ecra.blit(titulo_res, (sidebar_x + 15, 175))

        resolucoes = ["BFS", "A*", "Q-Learning"]
        y_start_res = 200
        item_h_res = 20
        spacing_res = 25

        for i, res in enumerate(resolucoes):
            by = y_start_res + i * spacing_res
            bx = sidebar_x + 15
            bw = SIDEBAR_W - 30

            is_active = (res == resolucao_atual)

            if is_active:
                btn_color = (6, 182, 212)     # Cyan vibrante
                text_color = (15, 16, 20)
            else:
                btn_color = (30, 41, 59)
                text_color = COR_TITULO_TXT

            btn_rect = pg.Rect(bx, by, bw, item_h_res)
            pg.draw.rect(self.ecra, btn_color, btn_rect, border_radius=4)
            pg.draw.rect(self.ecra, (51, 65, 85), btn_rect, 1, border_radius=4)

            lbl = self._fonte_hud.render(res, True, text_color)
            self.ecra.blit(lbl, (bx + 12, by + 2))

        # Divisor horizontal
        pg.draw.line(self.ecra, (30, 41, 59), (sidebar_x + 15, 280), (sidebar_x + SIDEBAR_W - 15, 280), 1)

        # ── 3. SECÇÃO: VELOCIDADE SIMULAÇÃO ──────────────────────────────────
        titulo_vel = self._fonte.render("VELOCIDADE SIMULAÇÃO", True, COR_RODAPE_TXT)
        self.ecra.blit(titulo_vel, (sidebar_x + 15, 290))
        
        velocidades = ["Lento", "Normal", "Rapido", "Turbo"]
        bx_start_vel = sidebar_x + 12
        bw_vel = 45
        bh_vel = 22
        
        for i, vel in enumerate(velocidades):
            bx = bx_start_vel + i * 50
            by = 315
            
            is_active = (vel == speed_level)
            if is_active:
                btn_color = (6, 182, 212)     # Cyan
                text_color = (15, 16, 20)
            else:
                btn_color = (30, 41, 59)      # Slate-800
                text_color = COR_TITULO_TXT
                
            btn_rect = pg.Rect(bx, by, bw_vel, bh_vel)
            pg.draw.rect(self.ecra, btn_color, btn_rect, border_radius=4)
            pg.draw.rect(self.ecra, (51, 65, 85), btn_rect, 1, border_radius=4)
            
            lbl = self._fonte_mapa.render(vel, True, text_color)
            self.ecra.blit(lbl, (bx + (bw_vel - lbl.get_width()) // 2, by + 3))

        # Divisor horizontal
        pg.draw.line(self.ecra, (30, 41, 59), (sidebar_x + 15, 350), (sidebar_x + SIDEBAR_W - 15, 350), 1)

        # ── 4. SECÇÃO: HISTÓRICO MAPAS ──────────────────────────────────────────
        titulo_hist = self._fonte.render("HISTÓRICO MAPAS", True, COR_RODAPE_TXT)
        self.ecra.blit(titulo_hist, (sidebar_x + 15, 360))
        
        y_start_hist = 385
        item_h_hist = 22
        spacing_hist = 25
        
        # Exibe até 7 mapas para caber confortavelmente em 540px de altura
        for i in range(min(len(historico), 7)):
            by = y_start_hist + i * spacing_hist
            bx = sidebar_x + 15
            bw = SIDEBAR_W - 30
            
            estado = historico[i]
            is_active = (i == historico_index)
            
            is_learned = False
            if resolucao_atual == "BFS":
                is_learned = estado.get("aprendido_bfs", False)
            elif resolucao_atual == "A*":
                is_learned = estado.get("aprendido_astar", False)
            elif resolucao_atual == "Q-Learning":
                is_learned = estado.get("aprendido_qlearning", False)
            
            if is_active:
                btn_color = (51, 65, 85)     # Slate-700
                border_color = (6, 182, 212)  # Cyan
            else:
                btn_color = (30, 41, 59)     # Slate-800
                border_color = (51, 65, 85)  # Slate-700
            
            btn_rect = pg.Rect(bx, by, bw, item_h_hist)
            pg.draw.rect(self.ecra, btn_color, btn_rect, border_radius=4)
            pg.draw.rect(self.ecra, border_color, btn_rect, 1, border_radius=4)
            
            algo_name = estado.get("algoritmo", "DFS")
            label_txt = self._fonte_mapa.render(f"Mapa #{i+1} - {algo_name}", True, COR_TITULO_TXT)
            self.ecra.blit(label_txt, (bx + 10, by + 3))
            
            dot_color = COR_META if is_learned else (100, 116, 139)
            pg.draw.circle(self.ecra, dot_color, (bx + bw - 15, by + item_h_hist // 2), 5)

    def obter_index_clicado(self, pos, total_itens):
        """Verifica qual elemento (algoritmo, resolucao, velocidade ou mapa) da sidebar foi clicado."""
        mx, my = pos
        sidebar_x = self.largura + self.m * 2
        
        if mx < sidebar_x:
            return None
        
        # 1. Clique nos Algoritmos de Geração (Y de 35 a 160)
        y_start_algo = 35
        item_h_algo = 20
        spacing_algo = 25
        algoritmos = ["DFS", "Prim", "Kruskal", "Eller", "Div. Recursiva"]
        
        for i, algo in enumerate(algoritmos):
            by = y_start_algo + i * spacing_algo
            bx = sidebar_x + 15
            bw = SIDEBAR_W - 30
            if bx <= mx <= bx + bw and by <= my <= by + item_h_algo:
                return ("algo", algo)

        # 2. Clique nos Algoritmos de Resolução (Y de 200 a 275)
        y_start_res = 200
        item_h_res = 20
        spacing_res = 25
        resolucoes = ["BFS", "A*", "Q-Learning"]

        for i, res in enumerate(resolucoes):
            by = y_start_res + i * spacing_res
            bx = sidebar_x + 15
            bw = SIDEBAR_W - 30
            if bx <= mx <= bx + bw and by <= my <= by + item_h_res:
                return ("resolucao", res)
                
        # 3. Clique nas Velocidades (Y de 315 a 337)
        if 315 <= my <= 337:
            velocidades = ["Lento", "Normal", "Rapido", "Turbo"]
            bx_start_vel = sidebar_x + 12
            bw_vel = 45
            for i, vel in enumerate(velocidades):
                bx = bx_start_vel + i * 50
                if bx <= mx <= bx + bw_vel:
                    return ("velocidade", vel)
                
        # 4. Clique nos Mapas (Y de 385 a 560)
        y_start_hist = 385
        item_h_hist = 22
        spacing_hist = 25
        
        for i in range(min(total_itens, 7)):
            by = y_start_hist + i * spacing_hist
            bx = sidebar_x + 15
            bw = SIDEBAR_W - 30
            if bx <= mx <= bx + bw and by <= my <= by + item_h_hist:
                return ("mapa", i)
                
        return None


    def _desenhar_obstaculo(self, rx, ry, lado):
        """Desenha uma calçada e barreira sutil na borda da célula para representar a parede."""
        cs = self.cs
        pw = PASSEIO_W

        if lado == "top":
            r_sidewalk = pg.Rect(rx, ry, cs, pw)
            r_barrier  = pg.Rect(rx, ry, cs, max(1, pw - 2))
        elif lado == "bottom":
            r_sidewalk = pg.Rect(rx, ry + cs - pw, cs, pw)
            r_barrier  = pg.Rect(rx, ry + cs - pw + 2, cs, max(1, pw - 2))
        elif lado == "left":
            r_sidewalk = pg.Rect(rx, ry, pw, cs)
            r_barrier  = pg.Rect(rx, ry, max(1, pw - 2), cs)
        else: # right
            r_sidewalk = pg.Rect(rx + cs - pw, ry, pw, cs)
            r_barrier  = pg.Rect(rx + cs - pw + 2, ry, max(1, pw - 2), cs)

        # Desenhar calçada (passeio)
        pg.draw.rect(self.ecra, COR_PASSEIO, r_sidewalk)
        # Desenhar a barreira física
        pg.draw.rect(self.ecra, COR_OBSTACULO, r_barrier)
        pg.draw.rect(self.ecra, COR_OBSTACULO_BORDA, r_barrier, 1)

    def _desenhar_carro(self, rx, ry):
        """Desenha uma silhueta de carro minimalista e limpa."""
        cs = self.cs
        cx = rx + cs // 2
        cy = ry + cs // 2

        # Dimensões baseadas no tamanho da célula
        w = int(cs * 0.55)
        h = int(cs * 0.38)

        # Corpo do carro
        car_rect = pg.Rect(cx - w//2, cy - h//2, w, h)
        pg.draw.rect(self.ecra, COR_CARRO, car_rect, border_radius=max(2, cs//12))

        # Vidro (para-brisa) simples
        vidro_w = int(w * 0.35)
        vidro_h = int(h * 0.7)
        # Centralizado ligeiramente à frente (direção padrão para a direita)
        vidro_rect = pg.Rect(cx - vidro_w//4, cy - vidro_h//2, vidro_w, vidro_h)
        pg.draw.rect(self.ecra, (30, 41, 59), vidro_rect, border_radius=1)

    def _desenhar_meta(self, rx, ry):
        """Desenha um losango esmeralda brilhante para a meta."""
        cs = self.cs
        cx = rx + cs // 2
        cy = ry + cs // 2
        size = cs // 3

        # Coordenadas do losango
        pontos = [
            (cx, cy - size),      # Topo
            (cx + size, cy),      # Direita
            (cx, cy + size),      # Fundo
            (cx - size, cy)       # Esquerda
        ]
        
        pg.draw.polygon(self.ecra, COR_META, pontos)
        pg.draw.polygon(self.ecra, (255, 255, 255), pontos, 1)