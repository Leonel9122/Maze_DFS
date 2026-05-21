class GerenciadorMapa:
    def __init__(self, ficheiro):
        self.matriz = self.carregar_mapa(ficheiro)

    # 1. Carregar mapa do ficheiro
    def carregar_mapa(self, ficheiro):
        matriz = []
        with open(ficheiro, 'r') as f:
            for linha in f:
                valores = linha.strip().split()
                matriz.append([int(v) for v in valores])
        return matriz

    # 2. Recorte 3x3 (sensor)
    def recorte_sensor(self, x, y):
        recorte = []

        for i in range(x - 1, x + 2):
            linha = []
            for j in range(y - 1, y + 2):
                if 0 <= i < len(self.matriz) and 0 <= j < len(self.matriz[0]):
                    linha.append(self.matriz[i][j])
                else:
                    linha.append(None)  # fora dos limites
            recorte.append(linha)

        return recorte

    # 3. Verificar colisão
    def eh_passavel(self, x, y):
        if 0 <= x < len(self.matriz) and 0 <= y < len(self.matriz[0]):
            return self.matriz[x][y] == 0
        return False