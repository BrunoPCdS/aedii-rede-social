# Relatório do Projeto — Rede Social Simplificada

## Integrantes

- Bruno Pinto Corrêa da Silva
- Lucas Cunha Rocha

## 1. O que foi feito

O programa implementa as consultas pedidas nas seções 3.1 a 3.7 do README:

- Busca de perfil por `@usuario`, com totais de seguidos, seguidores e posts.
- Sugestões de usuários a distância dois, priorizadas por conexões em comum.
- Componentes conexos e usuários isolados, tratando as conexões como não dirigidas.
- Busca de posts por intervalo inclusivo de datas, em ordem cronológica, exibindo a quantidade encontrada.
- Listas de usuários com mais seguidores e posts com mais curtidas.
- Ranking de engajamento, com desempate alfabético pelo nome de usuário.
- Menu interativo numerado, além da interface de linha de comando com ajuda, validação de parâmetros, saída JSON e códigos de saída apropriados.

## 2. Organização do código

- `py/aedlib.py`: lê os três CSVs, sem alterar os arquivos de dados.
- `py/main.py`: ponto de entrada conforme os exemplos do README.
- `py/rede_social/estruturas.py`: implementa `TabelaHash`, `HeapMaxima`, `GrafoSeguidores`, `NoAVLDePosts`, `ArvoreAVLDePosts` e `OrdenadorMergeSort`.
- `py/rede_social/aplicacao.py`: monta os índices e executa as operações da rede social usando as estruturas próprias.
- `py/rede_social/interface.py`: mostra o menu quando iniciado sem argumentos; também interpreta comandos, valida entradas e imprime texto ou JSON. No menu, os índices são carregados uma vez e reutilizados entre consultas.


## 3. Escolhas de implementação

### Tabela hash

A classe `TabelaHash` foi escolhida para encontrar usuários e IDs sem percorrer todas as listas de registros. A função de hash transforma cada chave em uma posição: lê os caracteres, multiplica o valor acumulado por 31 e soma o código do caractere. Escolhemos essa conta por ser simples de implementar e por considerar todos os caracteres da chave.

O tamanho padrão é 4099 posições, um pouco mais que o dobro dos 2.000 usuários previstos. A ideia é deixar espaço para as chaves e reduzir a quantidade média de colisões. Cada posição guarda uma lista; se chaves diferentes caírem na mesma posição, elas ficam nessa lista. Assim, a busca média é O(1), embora possa chegar a O(n) se muitas chaves colidirem.

### Grafo e busca

`GrafoSeguidores` usa listas de adjacência: para cada usuário, guarda quem ele segue e quem o segue. Escolhemos essa representação porque a rede tem muito menos conexões do que teria uma ligação entre todos os pares de usuários; as listas armazenam somente as conexões existentes e permitem percorrer diretamente os vizinhos.

Para sugerir pessoas, percorremos os usuários a distância dois (quem é seguido por alguém que o usuário já segue), contamos quantas conexões em comum cada candidato tem e excluímos o próprio usuário e quem ele já segue. A heap máxima ajuda a retirar primeiro os candidatos com maior pontuação. Essa escolha sucessiva do melhor candidato tem uma ideia gulosa, mas a estrutura usada para organizar os candidatos é a heap.

Para encontrar comunidades, escolhemos a busca em largura (BFS), que usa uma fila e visita os vizinhos de cada usuário até terminar o componente. Marcamos cada usuário visitado para não repetir o trabalho nem ficar presos em ciclos. A busca em profundidade (DFS) também poderia encontrar os componentes, mas usamos BFS por ser uma forma direta de percorrer a rede com uma fila.

Não usamos Dijkstra porque o projeto não pede caminhos de menor custo e as conexões não têm pesos. O que precisamos é encontrar quem está conectado a quem e sugerir candidatos a duas conexões de distância, então BFS e a contagem de caminhos de duas arestas atendem às tarefas.

### Heap

`HeapMaxima` foi escolhida porque as tarefas `top-seguidos` e `top-curtidos` precisam mostrar primeiro os maiores valores. A heap mantém o maior item na raiz; assim, removemos repetidamente o usuário ou post com maior prioridade até chegar a `k` resultados ou acabar os itens. A mesma heap é usada para ordenar as sugestões pela quantidade de conexões em comum.

### Árvore AVL

`ArvoreAVLDePosts` guarda os posts pela data, reunindo no mesmo nó os posts publicados no mesmo dia. Escolhemos AVL porque as rotações mantêm a árvore balanceada, evitando que ela fique parecida com uma lista. Isso permite inserir posts e procurar um intervalo sem percorrer todas as datas: a busca segue apenas os ramos que podem estar dentro dos limites.

### Ordenação

`OrdenadorMergeSort` foi escolhido para ordenar o ranking e os tamanhos das comunidades. O Merge Sort tem custo O(n log n) mesmo no pior caso, então seu tempo é previsível para a quantidade de dados do projeto. No ranking, usamos engajamento decrescente e `@usuario` crescente para desempatar.

Não são usados `dict`, `set`, `heapq`, `sorted()`, `.sort()`, `bisect`, `collections` ou bibliotecas externas para implementar as estruturas solicitadas.

### API de linha de comando

Os exemplos abaixo foram executados com `--json`; os resultados estão no formato JSON produzido pelo programa. Em resultados longos, a saída é resumida e a omissão é indicada por `...`.

| Comando e parâmetros | Exemplo de chamada | Saída observada |
|---|---|---|
| `buscar @usuario` | `python py/main.py buscar '@henrique_nascimento' --json` | `["@henrique_nascimento", "Henrique Nascimento", "2022-10-26", 10, 12, 8]` |
| `sugerir @usuario k` | `python py/main.py sugerir '@henrique_nascimento' 2 --json` | `[["@mateus_pereira2", "Mateus Pereira", 2], ["@sofia_freitas", "Sofia Freitas", 2]]` |
| `comunidades` | `python py/main.py comunidades --json` | `[76, [930, 620, 310, ...], 58]` — 76 componentes, tamanhos em ordem decrescente e 58 isolados. |
| `posts-entre data1 data2` | `python py/main.py posts-entre 2024-01-01 2024-01-31 --json` | `[0, []]` |
| `top-seguidos k` | `python py/main.py top-seguidos 3 --json` | `[["@nicolas_mendes", "Nicolas Mendes", 110], ["@renata_pinto", "Renata Pinto", 109], ["@mariana_costa", "Mariana Costa", 109]]` |
| `top-curtidos k` | `python py/main.py top-curtidos 3 --json` | `[["7571", "@zeca_pinto", "2025-06-16", 2988, "De jogo de fim viagem livro caf\u00e9 bom \u00e1rvore cansado estruturas"], ["17974", "@ursula_martins", "2025-01-17", 1274, "Sol caf\u00e9 finalmente ontem sabe algoritmo ruim"], ["11454", "@renata_souza2", "2026-06-03", 789, "Dados viagem algoritmo academia"]]` |
| `ranking [--limite N]` | `python py/main.py ranking --limite 3 --json` | `[[3012, "@zeca_pinto", "Zeca Pinto"], [1301, "@ursula_martins", "Úrsula Martins"], [939, "@renata_souza2", "Renata Souza"]]` |

`ajuda` lista os comandos. A opção `--json` troca a saída legível por JSON. Erros de validação são apresentados em mensagem clara e encerram a execução com status diferente de zero.

## 4. Complexidade

Considere `n` usuários, `E` conexões, `P` posts, `D` datas distintas, `k` resultados pedidos, `C` comunidades e `R` posts retornados. As complexidades abaixo descrevem cada consulta depois que os índices são carregados. Cada execução também inclui a preparação dos índices, que custa `O(n + E + P log D)` em média.

| Comando | Complexidade da consulta | Motivo |
|---|---:|---|
| `buscar @usuario` | `O(1)` média | Busca hash e consulta contagens já acumuladas. No pior caso, muitas colisões tornam a busca linear na lista de uma posição da tabela. |
| `sugerir @usuario k` | `O(S + A + n log n)` | `S` é o número de contas seguidas pela pessoa e `A` é o total de arestas percorridas a partir dessas contas. A heap recebe até `n` candidatos. |
| `comunidades` | `O(n + E + C log C)` | BFS percorre vértices e conexões; Merge Sort ordena os tamanhos dos componentes. |
| `posts-entre data1 data2` | `O(log D + R)` | A AVL busca os ramos do intervalo e visita os posts encontrados. |
| `top-seguidos k` | `O(n log n + k log n)` | Insere usuários na heap e remove até `k` máximos. |
| `top-curtidos k` | `O(P log P + k log P)` | Insere posts na heap e remove até `k` máximos. |
| `ranking` | `O(n log n)` | `n` é o número de usuários; calcula o engajamento e ordena todos com Merge Sort. |

## 5. Testes executados

Os comandos foram executados no PowerShell, a partir da raiz do repositório. O `@usuario` foi colocado entre aspas simples para evitar interpretação especial do PowerShell.

| Caso | Comando | Resultado observado |
|---|---|---|
| Compilação | `python -m compileall -q py` | Concluiu sem erros. |
| Ajuda | `python py/main.py ajuda` | Exibiu comandos e exemplos; status 0. |
| Usuário existente | `python py/main.py buscar '@henrique_nascimento'` | Exibiu Henrique Nascimento, cadastro em 2022-10-26, 10 seguidos, 12 seguidores e 8 posts. |
| Sugestões | `python py/main.py sugerir '@henrique_nascimento' 3` | Retornou três sugestões; as duas primeiras tinham duas conexões em comum. |
| Comunidades | `python py/main.py comunidades` | Encontrou 76 componentes e 58 usuários isolados; tamanhos em ordem decrescente. |
| Data com posts | `python py/main.py posts-entre 2025-09-01 2025-09-01` | Retornou 23 posts e a quantidade 23. |
| Intervalo sem posts | `python py/main.py posts-entre 2024-01-01 2024-01-31` | Retornou quantidade 0 e lista vazia. |
| Top seguidos | `python py/main.py top-seguidos 3` | Retornou os três primeiros; maior contagem observada: 110 seguidores. |
| Top curtidos | `python py/main.py top-curtidos 3` | Retornou posts com 2988, 1274 e 789 curtidas. |
| Ranking | `python py/main.py ranking --limite 3` | Retornou os três primeiros do ranking de engajamento. |
| JSON | `python py/main.py top-seguidos 2 --json` | Saída foi aceita pelo conversor JSON do PowerShell. |
| Usuário inexistente | `python py/main.py buscar '@nao_existe'` | Mensagem clara e status 1. |
| Datas invertidas | `python py/main.py posts-entre 2025-09-02 2025-09-01` | Mensagem de erro e status 1. |
| Data inexistente no calendário | `python py/main.py posts-entre 2025-02-30 2025-03-01` | Mensagem de data inválida e status 1. |
| Limite negativo | `python py/main.py sugerir '@henrique_nascimento' -1` | Mensagem clara e status 1. |
| Intervalo vazio em JSON | `python py/main.py posts-entre 2024-01-01 2024-01-31 --json` | JSON válido: `[0, []]`. |
| Limite zero | Validação direta de `listar_mais_seguidos(0)` e `listar_posts_mais_curtidos(0)` | As duas consultas devolveram listas vazias. |
| Limite maior que os dados | Validação direta com limites 10 acima do total de usuários e posts | Devolveu 2.000 usuários e 20.000 posts, sem erro. |
| Usuário isolado | Busca e sugestões para `@mariana_gomes` | Perfil sem seguidores e sem seguidos; sugestões vazias. |
| Sugestões sem autor ou seguidos | Conferência das sugestões de `@henrique_nascimento` | Nenhuma sugestão era o próprio usuário ou uma conta que ele já seguia. |
| `k` maior que candidatos | `python py/main.py sugerir '@henrique_nascimento' 999 --json` | Retornou os 65 candidatos disponíveis, sem erro; não tentou completar até 999. |
| Saída do menu | Seleção da opção `3` | Mostrou quantidade, tamanhos das comunidades e isolados com rótulos. |

