"""Manda um pacote de cada tipo do TR-03 e alguns pacotes "errados" para o Módulo 3.

Uso (da raiz do projeto, com o python -m modulo3 rodando):
    python -m experimentos.envia_tipos              # manda para 127.0.0.1
    python -m experimentos.envia_tipos 192.168.0.5  # manda para outro PC

Ferramenta de teste da etapa 5 (req. 6.1 e 7.1). Os formatos seguem as
tabelas 3.4.2, 3.4.5, 3.4.8 e 3.4.9 do TR-03 e o formato do Módulo 2 combinado em 05/12.
"""
import json
import socket
import sys
import time

HOST = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
PORTA = 8080    # combinada com o grupo em 05/12 (o TR dizia 5002)

agora_ms = int(time.time() * 1000)

VALIDOS = [
    # 99/1, tabela 3.4.2 (uma MU nova, para ver o gráfico aparecer)
    {"tipo": "MED_PERIODICA", "idMU": "MU-09", "sequencia": 1, "estado": "NORMAL",
     "rmsA": 4.0, "rmsB": 4.0, "rmsC": 4.0},
    # 101/1 no formato combinado com o Módulo 2 em 05/12 (substitui a tabela 3.4.7)
    {"tipo": "protection_event", "mcu_id": 3, "ts": agora_ms, "function": 50, "event": "start",
     "trip": True, "result50": 1, "result51": 0, "current": 812.5, "seq": 1},
    # 102/1, tabela 3.4.8 (Módulo 5)
    {"tipo": "ALARME_CEP", "idAlarme": 7, "codigoEvento": "QUEDA_ENERGIA",
     "latitude": -18.9186, "longitude": -48.2772, "raioM": 300, "qtdUnidades": 1250,
     "estado": "ATIVO"},
    # 103/1, tabela 3.4.5 (Módulo 6; não vai estar no sábado, mas o tipo existe)
    {"tipo": "EST_CHAVE", "idChave": "CH-03", "estado": "FECHADA", "idRequisicao": 0,
     "timestampMs": agora_ms},
    # 104/1, tabela 3.4.9 (Módulo 4)
    {"tipo": "RELATORIO_M4", "sequencia": 1, "timestampMs": agora_ms, "qtdCondicoes": 2,
     "condicoesAtendidas": [{"idCondicao": 1, "descricao": "corrente MU-02 > 100 A"}]},
]

ERRADOS = [
    # nome de campo com uma letra diferente: o erro mais provável na integração
    b'{"tipo": "MED_PERIODICA", "IdMU": "MU-01", "sequencia": 1, "estado": "NORMAL", "rmsA": 1.0, "rmsB": 1.0, "rmsC": 1.0}',
    # tipo com outro nome
    b'{"tipo": "MEDICAO", "idMU": "MU-01"}',
    # não é JSON
    b"MU-01;1.0;1.0;1.0",
]

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
for pacote in VALIDOS:
    sock.sendto(json.dumps(pacote).encode("utf-8"), (HOST, PORTA))
    print(f"enviado (válido):  {pacote['tipo']}")
for dados in ERRADOS:
    sock.sendto(dados, (HOST, PORTA))
    print(f"enviado (errado):  {dados[:50]!r}")
print(f"\n{len(VALIDOS)} válidos e {len(ERRADOS)} errados para {HOST}:{PORTA}")
