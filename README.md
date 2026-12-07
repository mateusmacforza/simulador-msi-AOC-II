# Simulador MSI — AOC II

## Objetivo

Simular eventos de coerência de cache pelo protocolo MSI em uma arquitetura multicore, com caches privadas diretamente mapeadas, endereços de 32 bits e palavras de 4 bytes. São avaliadas 18 combinações: 4, 8 ou 16 núcleos; 16, 32 ou 64 entradas; linhas de 64 ou 128 bytes.

## Instalação e execução

Na raiz do repositório, com Python 3.10 ou superior:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -v
python -m src.main
python validar_resultados.py
python gerar_graficos.py
```

O simulador utiliza a biblioteca padrão; pytest é usado nos testes, pandas e matplotlib nos gráficos. Os dois últimos scripts fazem parte do pacote complementar de análise.

Os arquivos de entrada devem estar em `traces/core4.txt`, `traces/core8.txt` e `traces/core16.txt`. Cada registro contém núcleo, operação (R/W) e endereço. Os identificadores dos núcleos são hexadecimais (0–f), com base de numeração zero por padrão; endereços também são hexadecimais por padrão, como `d R 0x100180D4`.

Opções: `--entrada`, `--saida`, `--base-endereco 10` para endereços decimais sem prefixo, `--base-nucleo 1` para deslocamento de uma unidade nos identificadores. Endereços com prefixo 0x são sempre hexadecimais.

## Arquitetura

- `src/cache.py`: linhas, cache, tag, índice, offset e hit/miss.
- `src/protocolo.py`: transições MSI, barramento, substituições, invalidações e write-back.
- `src/simulador.py`: configuração, execução, histórico e métricas.
- `src/main.py`: leitura, execução das 18 configurações e exportação CSV.
- `tests/test_simulador.py`: testes automatizados.
- `gerar_graficos.py`: gráficos reproduzíveis a partir do resumo.
- `validar_resultados.py`: conferência de consistência e inspeção dos eventos detalhados.

## Resultados

`results/` contém 18 relatórios detalhados e `resumo.csv`. Listas de eventos são serializadas em JSON dentro dos CSVs. `hit=True` indica hit; `False`, miss. As transições remotas são registradas quando mudam o estado. Taxa de misses = misses / total de operações × 100.

Nos arquivos fornecidos, foram executadas 128 operações por configuração (2.304 no total). A taxa de misses variou de 6,25% a 78,91%. Linhas de 128 B produziram mais misses, write-backs e invalidações que linhas de 64 B para cada trace. Alterar o número de entradas não modificou as métricas observadas. Essas conclusões se limitam aos traces avaliados; diferenças entre os arquivos não isolam o efeito do número de núcleos. Falso compartilhamento é hipótese a investigar nos registros detalhados.

Veja `docs/analise_resultados.md` e `results/graficos/`.
