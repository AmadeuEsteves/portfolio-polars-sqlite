# Relatório Gerencial de Performance: Pipeline Polars + SQLite

**Data do Teste:** 04 de dezembro de 2026  
**Volume de Dados:** 5.000.000 de registros (7 colunas na origem, 8 colunas no destino)  
**Ambiente:** Windows, Python 3.x (ambiente virtual), SQLite local.

## 1. Resumo Executivo

O pipeline executou com sucesso as etapas de extração, transformação e carga (ETL) de 5 milhões de registros. A adoção da engine ADBC (Apache Arrow Database Connectivity) para a etapa de carga resultou em uma redução de mais de 60% no tempo total de execução do pipeline, em comparação com a engine padrão do Polars (que utiliza a biblioteca Pandas internamente).

## 2. Resultados Detalhados

| Etapa do Pipeline | Engine 1 (Polars / SQLAlchemy) | Engine 2 (ADBC) | Análise Comparativa |
| :--- | :--- | :--- | :--- |
| 1. Leitura (Extract) | 35,59 s | 36,66 s | Tempo equivalente (limitado pelo I/O do SQLite). |
| 2. Transformação (Transform) | 0,31 s | 0,13 s | 58% mais rápido (processamento em memória). |
| 3. Escrita (Load) | 178,64 s | 43,88 s | 75% mais rápido (ganho principal). |
| **Tempo Total** | **214,58 s** (~3m 34s) | **80,68 s** (~1m 20s) | **Redução total de 2 minutos e 14 segundos.** |

## 3. Análise Técnica e Conclusões

1. **Identificação do Gargalo:** A etapa de leitura (SELECT) demandou tempo similar em ambas as engines (aproximadamente 36 segundos), pois ambas utilizam a mesma engine de leitura do Polars. No entanto, a etapa de escrita (INSERT) pela engine padrão consumiu 178 segundos, contra 44 segundos da engine ADBC.
2. **Eficiência do Formato Colunar:** A engine ADBC transfere os dados diretamente no formato Apache Arrow (colunar), eliminando a necessidade de conversão para o formato do Pandas e reduzindo a sobrecarga de comunicação com o banco de dados.
3. **Desempenho da Transformação:** O Polars processou o cálculo matemático (valor_unitario * quantidade) e os filtros em 5 milhões de linhas em menos de 0,2 segundos em ambos os cenários, demonstrando a eficiência da biblioteca no processamento em memória.

## 4. Recomendação Arquitetural

Para cenários que envolvam SQLite e volumetria na casa dos milhões de registros, recomenda-se a utilização da engine ADBC como padrão para rotinas de carga que exijam tempo de resposta otimizado. A engine padrão (Pandas) deve ser mantida apenas como alternativa (fallback) em caso de restrições de compatibilidade do ambiente.