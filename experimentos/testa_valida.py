from modulo3.recepcao import validar

# (entrada em bytes, resultado esperado)
# "dict" = deve devolver o dicionário; None = deve recusar
CASOS = [
    # válidos
    (b'{"tipo": "MED_PERIODICA", "idMU": "MU-01", "sequencia": 1, "estado": "NORMAL", "rmsA": 1.0, "rmsB": 1.0, "rmsC": 1.0}', "dict"),
    (b'{"tipo": "MED_PERIODICA", "idMU": "MU-01", "sequencia": 1, "estado": "NORMAL", "rmsA": 1.0, "rmsB": 1.0, "rmsC": 1.0, "extra": 5}', "dict"),  # campo a mais é ignorado (texto antes da tab. 3.4.2)

    # inválidos, na ordem dos testes da validar()
    (b'\xff\xfe', None),                                    # 1. bytes que não são texto
    (b'oi', None),                                          # 2. texto que não é JSON
    (b'', None),                                            # 2. vazio
    (b'[1, 2]', None),                                      # 3. JSON que não é dicionário
    (b'"MED_PERIODICA"', None),                             # 3. JSON que é só uma string
    (b'5', None),                                           # 3. JSON que é só um número
    (b'{"x": 1}', None),                                    # 4. sem "tipo"
    (b'{"tipo": ["MED_PERIODICA"]}', None),                 # 4b. "tipo" não é string
    (b'{"tipo": "BANANA"}', None),                          # 5. tipo desconhecido
    (b'{"tipo": "MED_PERIODICA", "idMU": "MU-01"}', None),  # 6. faltam campos obrigatórios
]

# --- percorrer CASOS, comparar e imprimir ✔/✗ ---
for entrada, esperado in CASOS:
    resultado = validar(entrada)

    if esperado is None:
        passou = resultado is None
        descricao = "recusar pacote"
    else:
        passou = isinstance(resultado, dict)
        descricao = "aceitar pacote"

    simbolo = "Passou" if passou else "Não passou"
    print(f"{simbolo} {entrada[:40]} (esperado: {descricao})")
