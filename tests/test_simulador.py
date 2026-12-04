
import pytest

from src.simulador import Simulador


def test_configuracao_valida():
    simulador = Simulador(4, 16, 64)

    assert simulador.num_nucleos == 4
    assert simulador.num_entradas == 16
    assert simulador.tamanho_linha == 64


def test_estruturas_iniciais():
    simulador = Simulador(4, 16, 64)

    assert simulador.caches == []
    assert simulador.historico == []


def test_nucleos_invalidos():
    with pytest.raises(ValueError):
        Simulador(5, 16, 64)


def test_entradas_invalidas():
    with pytest.raises(ValueError):
        Simulador(4, 20, 64)


def test_tamanho_linha_invalido():
    with pytest.raises(ValueError):
        Simulador(4, 16, 32)
