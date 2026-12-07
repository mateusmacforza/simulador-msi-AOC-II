"""Confere os CSVs e busca evidências de compartilhamento entre sub-blocos."""
import csv
import json
import math
from pathlib import Path
from itertools import product


def ler_csv(caminho):
    with caminho.open(encoding='utf-8-sig', newline='') as arquivo:
        return list(csv.DictReader(arquivo))


def exigir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def validar(pasta=Path('results')):
    resumo = ler_csv(pasta / 'resumo.csv')
    esperados = set(product((4,8,16), (16,32,64), (64,128)))
    chaves = [(int(r['num_nucleos']), int(r['num_entradas']), int(r['tamanho_linha'])) for r in resumo]
    exigir(len(chaves)==18 and set(chaves)==esperados, 'Matriz de experimentos incorreta')
    for r, (n,e,t) in zip(resumo, chaves):
        nome = f'core{n}_entradas{e}_linha{t}.csv'
        total,hits,misses,wb,inv = (int(r[k]) for k in ('total_operacoes','hits','misses','write_backs','invalidacoes'))
        exigir(total>0 and hits+misses==total and min(hits,misses,wb,inv)>=0, nome+': contadores inválidos')
        exigir(math.isclose(float(r['taxa_misses']),100*misses/total), nome+': taxa incorreta')
        caminho = pasta / nome
        if not caminho.exists():
            print(f'{nome}: resumo OK; detalhado ausente')
            continue
        linhas = ler_csv(caminho)
        exigir(all(x['hit'] in ('True','False') for x in linhas), nome+': hit inválido')
        exigir((len(linhas),sum(x['hit']=='True' for x in linhas),sum(int(x['write_backs']) for x in linhas),sum(int(x['invalidacoes']) for x in linhas))==(total,hits,wb,inv), nome+': divergência com resumo')
        substituicoes = 0
        wb_local = 0
        candidatos = 0
        # Último endereço acessado por núcleo em cada bloco ainda válido.
        ultimos = {}
        for x in linhas:
            core, end = int(x['nucleo']), int(x['endereco'])
            bloco = end//t
            exigir(0<=core<n and 0<=end<2**32 and int(x['indice'])==bloco%e and int(x['tag'])==bloco//e, nome+': mapeamento incorreto')
            eventos = json.loads(x['transicoes_barramento'])
            wbs = json.loads(x['eventos_write_back'])
            exigir(len(wbs)==int(x['write_backs']), nome+': eventos WB divergentes')
            exigir(sum(z['transicao'].endswith('-> I') for z in eventos)==int(x['invalidacoes']), nome+': invalidações divergentes')
            if x['substituicao']:
                substituicoes += 1
                antigo = json.loads(x['substituicao'])
                ultimos.pop((core,int(antigo['endereco'])//t),None)
            wb_local += sum(z['motivo']=='substituicao' for z in wbs)
            for z in eventos:
                if z['transicao'].endswith('-> I'):
                    anterior = ultimos.pop((int(z['nucleo']),bloco),None)
                    if t==128 and anterior is not None and anterior//64 != end//64:
                        candidatos += 1
            ultimos[(core,bloco)] = end
        print(f'{nome}: OK | substituições={substituicoes} | WB local={wb_local} | candidatos a falso compartilhamento entre metades de 64 B={candidatos}')
    print('Resumo validado. Candidatos são indícios, não classificação definitiva de misses.')

if __name__ == '__main__':
    validar()
