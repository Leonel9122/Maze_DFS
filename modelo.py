class Mapa:
    def __init__(self, filename):
        self.grid = self.carregar_mapa(filename)
        self.rows = len(self.grid)
        self.cols = len(self.grid[0]) if self.rows > 0 else 0

    def carregar_mapa(self, filename):
        mapa = []
        with open(filename, 'r') as f:
            for line in f:
                # Transforma a linha "0 0 1" numa lista [0, 0, 1]
                mapa.append([int(x) for x in line.split()])
        return mapa

    def get_sensor_data(self, x, y):
        # Lógica de sensores (N, S, E, O)
        sensores = {}
        if y > 0: sensores['N'] = self.grid[y-1][x]
        else: sensores['N'] = 1 # Parede se estiver no limite
        
        if y < self.rows - 1: sensores['S'] = self.grid[y+1][x]
        else: sensores['S'] = 1
        
        if x < self.cols - 1: sensores['E'] = self.grid[y][x+1]
        else: sensores['E'] = 1
        
        if x > 0: sensores['O'] = self.grid[y][x-1]
        else: sensores['O'] = 1
        
        return sensores