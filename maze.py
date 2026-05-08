import pygame as pg
import random
import numpy as np
import mazelib as mz
import matplotlib.pyplot as plt
from mazelib.generate.BacktrackingGenerator import BacktrackingGenerator
from maze_utils import mazes

# Regras do gerador:
#   1. A borda exterior do labirinto é SEMPRE parede (o agente não sai pelos limites)
#   2. O gerador NÃO visita células que já foram visitadas (evita ciclos)
#   3. O agente só se move para células com valor 0 (caminho livre)
#   4. Entrada e saída são definidas manualmente após a geração do labirinto

import pygame
import random

# --- Configuração ---
COLS, ROWS = 20, 20          # número de células
CELL = 25                    # tamanho de cada célula em pixels
WALL = 2                     # espessura da parede (estilo da imagem)
MARGIN = 20                  # margem à volta
WIDTH  = 540
HEIGHT = 540 

WHITE  = (255, 255, 255)
BLACK  = (20,  20,  20)
GREEN  = (60,  180, 80)
RED    = (220, 60,  60)



def gerar_labirinto(cols, rows):
    
    visitados = set()
    paredes_removidas = set()

    def dfs(cx, cy):
        visitados.add((cx, cy))
        direcoes = [(0,-1),(0,1),(-1,0),(1,0)]
        random.shuffle(direcoes)

        for dx, dy in direcoes:
            nx, ny = cx+dx, cy+dy
            if 0 <= nx < cols and 0 <= ny < rows and (nx,ny) not in visitados:
                paredes_removidas.add(frozenset({(cx,cy),(nx,ny)}))
                dfs(nx, ny)

    dfs(0, 0)
    return paredes_removidas

def desenhar(screen, paredes_removidas, agente, destino):
    screen.fill(WHITE)

    # Borda exterior
    pygame.draw.rect(screen, BLACK,
        (MARGIN, MARGIN, COLS*CELL, ROWS*CELL), WALL)

    # Paredes internas
    for r in range(ROWS):
        for c in range(COLS):
            x = MARGIN + c * CELL
            y = MARGIN + r * CELL

            # Parede DIREITA da célula (c,r)
            if c+1 < COLS:
                if frozenset({(c,r),(c+1,r)}) not in paredes_removidas:
                    pygame.draw.line(screen, BLACK,
                                     (x+CELL, y), (x+CELL, y+CELL), WALL)

            # Parede BAIXO da célula (c,r)
            if r+1 < ROWS:
                if frozenset({(c,r),(c,r+1)}) not in paredes_removidas:
                    pygame.draw.line(screen, BLACK,
                                     (x, y+CELL), (x+CELL, y+CELL), WALL)

    # Destino (quadrado vermelho)
    dx = MARGIN + destino[0] * CELL + CELL//4
    dy = MARGIN + destino[1] * CELL + CELL//4
    pygame.draw.rect(screen, RED, (dx, dy, CELL//2, CELL//2))

    # Agente (círculo verde)
    ax = MARGIN + agente[0] * CELL + CELL//2
    ay = MARGIN + agente[1] * CELL + CELL//2
    pygame.draw.circle(screen, GREEN, (ax, ay), CELL//3)

    pygame.display.flip()


# ---------------------------------------------------------------
# LOOP PRINCIPAL
# ---------------------------------------------------------------
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("SARLab — Labirinto")
    clock = pygame.time.Clock()

    paredes_removidas = gerar_labirinto(COLS, ROWS)
    agente   = [0, 0]                    # posição inicial (coluna, linha)
    destino  = (COLS-1, ROWS-1)         # canto inferior direito

    MOVER = {
        pygame.K_UP:    (0, -1),
        pygame.K_DOWN:  (0,  1),
        pygame.K_LEFT:  (-1, 0),
        pygame.K_RIGHT: ( 1, 0),
    }

    rodando = True
    while rodando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_r:          
                    paredes_removidas = gerar_labirinto(COLS, ROWS)
                    agente = [0, 0]

                elif evento.key in MOVER:
                    dx, dy = MOVER[evento.key]
                    nx, ny = agente[0]+dx, agente[1]+dy
                    # Só move se a parede foi removida
                    if (0 <= nx < COLS and 0 <= ny < ROWS and
                            frozenset({(agente[0],agente[1]),(nx,ny)})
                            in paredes_removidas):
                        agente = [nx, ny]

        desenhar(screen, paredes_removidas, agente, destino)

        if tuple(agente) == destino:
            font = pygame.font.SysFont(None, 48)
            txt  = font.render("Chegaste! R para novo", True, (0,120,200))
            screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2))
            pygame.display.flip()

        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()