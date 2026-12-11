import pytest
from app.regras import (
    calcular_minutos_trabalhados,
    aplicar_tolerancia_clt,
    validar_intervalo_intrajornada,
    atualizar_banco_horas,
    validar_sequencia
)

# TU01 - Calcular jornada com intervalo
def test_calcular_jornada_com_intervalo():
    marcacoes = {
        "entrada": "08:00",
        "inicio_intervalo": "12:00",
        "fim_intervalo": "13:00",
        "saida": "17:00"
    }
    resultado = calcular_minutos_trabalhados(marcacoes)
    assert resultado == 480

# TU02 - Aplicar tolerância legal
def test_aplicar_tolerancia_legal():
    resultado = aplicar_tolerancia_clt(
        5,
        variacao_entrada=0,
        variacao_saida=5
    )
    assert resultado == 0

# TU03 - Calcular horas extras
def test_calcular_horas_extras():
    marcacoes = {
        "entrada": "08:00",
        "inicio_intervalo": "12:00",
        "fim_intervalo": "13:00",
        "saida": "17:30"
    }
    trabalhado = calcular_minutos_trabalhados(marcacoes)
    diferenca = trabalhado - 480
    extras = aplicar_tolerancia_clt(diferenca, variacao_entrada=0, variacao_saida=30)
    assert extras == 30

# TU04 - Validar intervalo intrajornada
def test_validar_intervalo_intrajornada():
    marcacoes = {
        "entrada": "08:00",
        "inicio_intervalo": "12:00",
        "fim_intervalo": "12:30",
        "saida": "16:30"
    }
    suprimidos = validar_intervalo_intrajornada(marcacoes, minutos_trabalhados=480)
    assert suprimidos == 30

# TU05 - Atualizar banco de horas
def test_atualizar_banco_horas():
    saldo_final = atualizar_banco_horas(saldo_atual=60, movimentacoes=[30, -15])
    assert saldo_final == 75

# TU06 - Sequência inválida de horários
def test_sequencia_invalida():
    marcacoes = {
        "entrada": "08:00",
        "inicio_intervalo": "13:00",
        "fim_intervalo": "12:00",
        "saida": "17:00"
    }
    with pytest.raises(ValueError):
        calcular_minutos_trabalhados(marcacoes)