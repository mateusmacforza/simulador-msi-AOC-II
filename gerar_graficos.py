"""Gera gráficos a partir do resumo das 18 configurações MSI."""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def gerar_graficos(arquivo, pasta):
    dados = pd.read_csv(arquivo)
    pasta.mkdir(parents=True, exist_ok=True)
    # Cada painel comparativo usa 16 entradas; não mistura configurações.
    recorte = dados[dados.num_entradas == 16]
    for campo, titulo, eixo in [
        ('taxa_misses', 'Taxa de misses', 'Misses (%)'),
        ('write_backs', 'Operações de write-back', 'Quantidade'),
        ('invalidacoes', 'Invalidações forçadas', 'Quantidade')]:
        tabela = recorte.pivot(index='num_nucleos', columns='tamanho_linha', values=campo)
        tabela.columns = [f'{c} B' for c in tabela.columns]
        ax = tabela.plot.bar(figsize=(9, 5), rot=0, width=.72)
        ax.set(title=f'{titulo} — 16 entradas por cache', xlabel='Número de núcleos', ylabel=eixo)
        ax.legend(title='Tamanho da linha')
        ax.set_ylim(bottom=0, top=100 if campo == 'taxa_misses' else tabela.max().max()*1.2)
        for barras in ax.containers:
            ax.bar_label(barras, fmt='%.2f' if campo == 'taxa_misses' else '%d', padding=3, fontsize=9)
        ax.figure.tight_layout()
        ax.figure.savefig(pasta / f'{campo}.png', dpi=200)
        plt.close(ax.figure)
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for (n, t), grupo in dados.groupby(['num_nucleos', 'tamanho_linha']):
        grupo = grupo.sort_values('num_entradas')
        ax.plot(grupo.num_entradas, grupo.taxa_misses, marker='o', label=f'{n} núcleos / {t} B')
    ax.set(title='Influência da quantidade de entradas', xlabel='Entradas por cache', ylabel='Misses (%)', xticks=[16,32,64], ylim=(0,100))
    ax.legend(ncol=2, fontsize=9)
    fig.tight_layout()
    fig.savefig(pasta / 'influencia_entradas.png', dpi=200)
    plt.close(fig)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--entrada', type=Path, default=Path('results/resumo.csv'))
    parser.add_argument('--saida', type=Path, default=Path('results/graficos'))
    args = parser.parse_args()
    gerar_graficos(args.entrada, args.saida)
