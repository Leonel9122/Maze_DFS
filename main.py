from gerenciador_mapa import GerenciadorMapa

# Carregar mapa
mapa = GerenciadorMapa("cidade.txt")

print("Mapa carregado:")
for linha in mapa.matriz:
    print(linha)

# Testar recorte 3x3
print("\nRecorte 3x3 na posição (2,2):")
recorte = mapa.recorte_sensor(2, 2)
for linha in recorte:
    print(linha)

# Testar colisão
print("\nTeste de colisão:")
print("(0,0):", mapa.eh_passavel(0, 0))  # True
print("(0,2):", mapa.eh_passavel(0, 2))  # False