# Análise dos resultados — MSI

## Evidências confirmadas no resumo oficial

A matriz contém 18 configurações distintas, 128 operações em cada uma e 2.304 operações no total. Em todas as linhas, hits + misses = total e a taxa de misses corresponde ao cálculo esperado. Os resultados são iguais para 16, 32 e 64 entradas dentro de cada combinação de núcleo e tamanho de linha.

| Núcleos | Linha | Hits | Misses | Taxa (%) | Write-backs | Invalidações |
|---:|---:|---:|---:|---:|---:|---:|
|4|64|120|8|6,25|3|3|
|4|128|83|45|35,16|40|42|
|8|64|72|56|43,75|47|51|
|8|128|45|83|64,84|57|80|
|16|64|41|87|67,97|55|82|
|16|128|27|101|78,91|59|98|

A mudança de 64 para 128 bytes elevou a taxa de misses em 28,91, 21,09 e 10,94 pontos percentuais, respectivamente, nos traces de 4, 8 e 16 núcleos. Também elevou write-backs e invalidações em todos os casos. A menor taxa foi 6,25% e a maior 78,91%, ambas empatadas entre as três quantidades de entradas.

## Hipóteses e limites

- Linhas maiores podem agrupar palavras acessadas por núcleos distintos e aumentar invalidações por falso compartilhamento. O resumo não prova o mecanismo. O script de validação procura invalidações entre acessos recentes em metades diferentes de uma linha de 128 B, que são indícios, não prova de independência de dados nem classificação definitiva de misses.
- A invariância com o número de entradas sugere que aumentar a capacidade não resolveu os misses dessas sequências. Para fundamentar, verificar substituições locais, inclusive limpas, e write-backs por substituição.
- Os três traces são distintos: não é possível atribuir causalmente todas as diferenças ao número de núcleos.
- Não foram simulados ciclos, latência, IPC ou tempo de execução. Menor taxa de misses não implica necessariamente menor tempo real.

## Conferência detalhada pendente

Os 18 CSVs detalhados não foram fornecidos nesta conversa. Execute `python validar_resultados.py` na raiz do projeto para reconciliar contadores, conferir tag e índice, eventos de write-back e invalidações e levantar substituições e candidatos a falso compartilhamento. O script não constitui uma verificação formal de toda a máquina de estados. A validação dos testes automatizados (11 aprovados) e execução oficial (18 configurações) foi informada pelo terminal do integrante.

## Roteiro sugerido para os slides

1. Objetivo e arquitetura multicore; estados MSI.
2. Mapeamento direto, transações e regras de contabilização.
3. Metodologia: 18 configurações, 128 operações cada, três traces.
4. Gráficos: taxa de misses, write-backs, invalidações e influência das entradas.
5. Conclusões observadas e limites; distinguir hipótese de evidência.

Fonte: `results/resumo.csv` fornecido pelo integrante. Os três gráficos de barras utilizam 16 entradas; o gráfico de linhas compara todas as entradas.
