import pygame

class CidadeView:
    def __init__(self, largura, altura, tamanho_celula):
        pygame.init()
        self.tamanho_celula = tamanho_celula
        self.ecra = pygame.display.set_mode((largura, altura))
        pygame.display.set_caption("SARLab - Simulação de Satélite")

        # --- CARREGAMENTO DE IMAGENS (SPRITES) ---
        # Certifica-te de que tens estas imagens na mesma pasta
        try:
            # 1. Carrega as imagens
            img_estrada = pygame.image.load("estrada.png").convert_alpha()
            img_parede = pygame.image.load("parede.png").convert_alpha()
            img_carro = pygame.image.load("carro.png").convert_alpha()
            self.img_fundo = pygame.image.load("fundo.png").convert_alpha()

            # 2. Redimensiona as imagens para o tamanho exato da célula
            self.spr_estrada = pygame.transform.scale(img_estrada, (tamanho_celula, tamanho_celula))
            self.spr_parede = pygame.transform.scale(img_parede, (tamanho_celula, tamanho_celula))
            self.spr_carro = pygame.transform.scale(img_carro, (tamanho_celula, tamanho_celula))
            
            # Redimensiona o fundo para o tamanho da janela
            self.spr_fundo = pygame.transform.scale(self.img_fundo, (largura, altura))
            
            self.usar_sprites = True
            print("Visualização de Satélite ativada com sucesso!")
            
        except pygame.error as e:
            print(f"Aviso: Não foi possível carregar as imagens. Usando cores básicas. Erro: {e}")
            self.usar_sprites = False
            # Cores de emergência (iguais às que tinhas)
            self.cores = {0: (100, 100, 100), 1: (30, 30, 30), "agente": (255, 255, 0)}

    def atualizar(self, matriz, pos_robo):
        # 1. Desenha o fundo (relva geral)
        if self.usar_sprites:
            self.ecra.blit(self.spr_fundo, (0, 0))
        else:
            self.ecra.fill((255, 255, 255)) # Branco se falhar

        # 2. Percorre a matriz e desenha as texturas do labirinto
        for l, linha in enumerate(matriz):
            for c, valor in enumerate(linha):
                # Calcula a coordenada (x, y) no ecrã
                x_ecra = c * self.tamanho_celula
                y_ecra = l * self.tamanho_celula
                
                if self.usar_sprites:
                    # Desenha a estrada onde é 0 e o obstáculo onde é 1
                    imagem = self.spr_estrada if valor == 0 else self.spr_parede
                    self.ecra.blit(imagem, (x_ecra, y_ecra))
                else:
                    # Lógica antiga de cores sólidas se não houver imagens
                    cor = self.cores.get(valor, (0,0,0))
                    pygame.draw.rect(self.ecra, cor, (x_ecra, y_ecra, self.tamanho_celula, self.tamanho_celula))
                    pygame.draw.rect(self.ecra, (200,200,200), (x_ecra, y_ecra, self.tamanho_celula, self.tamanho_celula), 1)

        # 3. Desenha o Carro (por cima de tudo)
        x_carro = pos_robo[0] * self.tamanho_celula
        y_carro = pos_robo[1] * self.tamanho_celula
        
        if self.usar_sprites:
            # Centra o carro na célula
            self.ecra.blit(self.spr_carro, (x_carro, y_carro))
        else:
            # Círculo amarelo antigo
            centro = (x_carro + self.tamanho_celula // 2, y_carro + self.tamanho_celula // 2)
            pygame.draw.circle(self.ecra, self.cores["agente"], centro, self.tamanho_celula // 3)

        pygame.display.flip()