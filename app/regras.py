def _para_minutos(hora_str: str) -> int:
    h, m = map(int, hora_str.split(":"))
    return h * 60 + m

def formatar_horas(minutos: int) -> str:
    horas = abs(minutos) // 60
    mins = abs(minutos) % 60
    sinal = "-" if minutos < 0 else ""
    return f"{sinal}{horas:02d}:{mins:02d}"

def validar_sequencia(marcacoes: dict) -> bool:
    t_entrada = _para_minutos(marcacoes["entrada"])
    t_ini_int = _para_minutos(marcacoes["inicio_intervalo"])
    t_fim_int = _para_minutos(marcacoes["fim_intervalo"])
    t_saida = _para_minutos(marcacoes["saida"])
    return t_entrada < t_ini_int < t_fim_int < t_saida

def calcular_minutos_trabalhados(marcacoes: dict) -> int:
    if not validar_sequencia(marcacoes):
        raise ValueError("Sequência de horários inválida.")
    
    manha = _para_minutos(marcacoes["inicio_intervalo"]) - _para_minutos(marcacoes["entrada"])
    tarde = _para_minutos(marcacoes["saida"]) - _para_minutos(marcacoes["fim_intervalo"])
    return manha + tarde

def aplicar_tolerancia_clt(diferenca_minutos: int, variacao_entrada: int = 0, variacao_saida: int = 0) -> int:
    # Art. 58 § 1º CLT: até 5 min por batida e máximo 10 min no total diário
    if abs(variacao_entrada) <= 5 and abs(variacao_saida) <= 5 and abs(diferenca_minutos) <= 10:
        return 0
    return diferenca_minutos

def validar_intervalo_intrajornada(marcacoes: dict, minutos_trabalhados: int) -> int:
    # Art. 71 CLT: jornada > 6h (360 min) exige no mínimo 60 min de intervalo
    intervalo = _para_minutos(marcacoes["fim_intervalo"]) - _para_minutos(marcacoes["inicio_intervalo"])
    if minutos_trabalhados > 360 and intervalo < 60:
        return 60 - intervalo
    return 0

def atualizar_banco_horas(saldo_atual: int, movimentacoes: list[int]) -> int:
    return saldo_atual + sum(movimentacoes)