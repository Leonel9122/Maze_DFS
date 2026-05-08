import pygame
import sys
from modelo import Mapa # O ficheiro que o Colega 1 fez

class SimuladorController:
    def __init__(self):
        # 1. Carrega os dados do mapa (Trabalho do Colega 1)
        self.mapa = Mapa("mapa.txt") 
        
        # 2. Configurações de exibição baseadas no mapa carregado
        self.TAMANHO_CELULA = 150
        largura = self.mapa.cols * self.TAMANHO_CELULA
        altura = self.mapa.rows * self.TAMANHO_CELULA
        
        # 3. Inicializa a tua View
        from view import CidadeView
        self.view = CidadeView(largura, altura, self.TAMANHO_CELULA)
        
        # 4. Estado inicial do robô (Pode vir da lógica do Colega 2 depois)
        self.pos_robo = [0, 0] 

    def processar_movimento(self, dx, dy):
        novo_x = self.pos_robo[0] + dx
        novo_y = self.pos_robo[1] + dy
        
        # Verifica se está dentro dos limites (Lógica que estava na imagem do colega)
        if 0 <= novo_x < self.mapa.cols and 0 <= novo_y < self.mapa.rows:
            # Verifica se é estrada (0)
            if self.mapa.grid[novo_y][novo_x] == 0:
                self.pos_robo = [novo_x, novo_y]
                # Aqui podes imprimir os sensores no terminal para testar
                print(f"Sensores: {self.mapa.get_sensor_data(novo_x, novo_y)}")

    def executar(self):
        pygame.init()
        relogio = pygame.time.Clock()

        while True:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                # Controlo manual para testar o mapa e colisões
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_UP:    self.processar_movimento(0, -1)
                    if evento.key == pygame.K_DOWN:  self.processar_movimento(0, 1)
                    if evento.key == pygame.K_LEFT:  self.processar_movimento(-1, 0)
                    if evento.key == pygame.K_RIGHT: self.processar_movimento(1, 0)

            # Atualiza a imagem no ecrã
            self.view.atualizar(self.mapa.grid, self.pos_robo)
            relogio.tick(30) # 30 FPS para não sobrecarregar o PC

def main():
    simulador = SimuladorController()
    simulador.executar()