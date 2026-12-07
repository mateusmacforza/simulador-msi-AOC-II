import argparse
import csv
import json
from pathlib import Path
from .simulador import Simulador


def ler_arquivo(caminho, num_nucleos, base_endereco=16, base_nucleo=0):
    operacoes = []
    with open(caminho, encoding='utf-8-sig') as arquivo:
        for numero, linha in enumerate(arquivo, 1):
            linha = linha.split('#', 1)[0].strip()
            if not linha:
                continue
            try:
                nucleo, operacao, endereco = linha.replace(',', ' ').split()
                nucleo = int(nucleo, 16) - base_nucleo
                endereco = int(endereco, 16 if endereco.lower().startswith('0x') else base_endereco)
                operacao = operacao.upper()
                if not 0 <= nucleo < num_nucleos or operacao not in ('R', 'W') or not 0 <= endereco < 2**32:
                    raise ValueError('Valores fora dos limites.')
                operacoes.append((nucleo, operacao, endereco))
            except ValueError as erro:
                raise ValueError(f'{caminho}:{numero}: {linha!r}: {erro}') from erro
    if not operacoes:
        raise ValueError(f'Arquivo sem operações: {caminho}')
    return operacoes


def gerar_relatorio(caminho, registros):
    with open(caminho, 'w', newline='', encoding='utf-8') as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(registros[0]))
        escritor.writeheader()
        for registro in registros:
            escritor.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v for k, v in registro.items()})


def executar_simulacao(operacoes, nucleos, entradas, tamanho):
    simulador = Simulador(nucleos, entradas, tamanho)
    for operacao in operacoes:
        simulador.executar(*operacao)
    return simulador


def executar_experimentos(pasta_entrada, pasta_saida, base_endereco=16, base_nucleo=0):
    entradas_por_nucleo = {n: ler_arquivo(pasta_entrada / f'core{n}.txt', n, base_endereco, base_nucleo) for n in (4, 8, 16)}
    pasta_saida.mkdir(parents=True, exist_ok=True)
    resumos = []
    for nucleos, operacoes in entradas_por_nucleo.items():
        for entradas in (16, 32, 64):
            for tamanho in (64, 128):
                sim = executar_simulacao(operacoes, nucleos, entradas, tamanho)
                nome = f'core{nucleos}_entradas{entradas}_linha{tamanho}.csv'
                gerar_relatorio(pasta_saida / nome, sim.historico)
                resumos.append(sim.obter_resumo())
                print(f'Concluído: {nome}')
    gerar_relatorio(pasta_saida / 'resumo.csv', resumos)
    return resumos


def main():
    parser = argparse.ArgumentParser(description='Simulador MSI')
    parser.add_argument('--entrada', type=Path, default=Path('traces'))
    parser.add_argument('--saida', type=Path, default=Path('results'))
    parser.add_argument('--base-endereco', type=int, choices=(10, 16), default=16)
    parser.add_argument('--base-nucleo', type=int, choices=(0, 1), default=0)
    args = parser.parse_args()
    executar_experimentos(args.entrada, args.saida, args.base_endereco, args.base_nucleo)

if __name__ == '__main__':
    main()
