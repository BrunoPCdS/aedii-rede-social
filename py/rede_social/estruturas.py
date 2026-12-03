"""Estruturas de dados próprias usadas pela rede social."""


# Esta classe guarda os registros em baldes e resolve colisões por encadeamento.
class TabelaHash:
    """Tabela própria de chave e valor, com listas para tratar colisões.

    A consulta tem custo médio O(1), dependendo da distribuição das chaves.
    """

    # Inicializa a tabela; cada posição recebe uma lista para armazenar colisões.
    def __init__(self, tamanho=4099):
        """Cria os baldes vazios.

        Args:
            tamanho: quantidade de posições disponíveis na tabela.
        """
        self.tamanho = tamanho
        self.baldes = [[] for _ in range(tamanho)]

    # Converte a chave em uma posição válida usando uma função polinomial própria.
    def calcular_indice(self, chave):
        """Calcula a posição da chave em O(tamanho da chave).

        Args:
            chave: valor que será transformado em texto para calcular o hash.
        Returns:
            Índice entre zero e tamanho da tabela menos um.
        """
        texto = str(chave)
        valor = 0
        for caractere in texto:
            valor = (valor * 31 + ord(caractere)) % self.tamanho
        return valor

    # Insere uma nova chave ou atualiza o valor se ela já estiver cadastrada.
    def inserir(self, chave, valor):
        """Insere ou atualiza um par, percorrendo apenas seu balde.

        Args:
            chave: identificador usado para localizar o valor.
            valor: registro associado à chave.
        Returns:
            Não retorna valor. O custo médio é O(1), além do tamanho do balde.
        """
        balde = self.baldes[self.calcular_indice(chave)]
        for entrada in balde:
            if entrada[0] == chave:
                entrada[1] = valor
                return
        balde.append([chave, valor])

    # Procura a chave somente no balde calculado e devolve seu valor, se existir.
    def buscar(self, chave):
        """Procura uma chave no balde correspondente.

        Args:
            chave: identificador do valor procurado.
        Returns:
            Valor encontrado ou None. Custo médio O(1), pior caso O(n) no balde.
        """
        for entrada in self.baldes[self.calcular_indice(chave)]:
            if entrada[0] == chave:
                return entrada[1]
        return None


# A heap mantém o item de maior prioridade na raiz para consultas de top-k.
class HeapMaxima:
    """Heap binária própria que mantém a maior prioridade na raiz.

    Cada item armazena [prioridade, valor], e a estrutura é usada nos top-k.
    """

    def __init__(self):
        """Cria uma heap vazia representada por lista simples."""
        self.itens = []

    # Inclui o item no fim e sobe seus pais até restabelecer a ordem da heap.
    def inserir(self, prioridade, valor):
        """Adiciona um item e sobe pela árvore para manter a heap.

        Args:
            prioridade: número usado para comparar os itens.
            valor: registro que será devolvido junto da prioridade.
        Returns:
            Não retorna valor. Custo O(log n).
        """
        self.itens.append([prioridade, valor])
        indice = len(self.itens) - 1
        while indice > 0:
            pai = (indice - 1) // 2
            if self.itens[pai][0] >= self.itens[indice][0]:
                break
            self.itens[pai], self.itens[indice] = self.itens[indice], self.itens[pai]
            indice = pai

    # Remove a raiz, coloca o último item no lugar e desce até restaurar a heap.
    def remover_maximo(self):
        """Remove e devolve o item de maior prioridade.

        Returns:
            Par [prioridade, valor], ou None se a heap estiver vazia.
            Custo O(log n).
        """
        if not self.itens:
            return None
        maior = self.itens[0]
        ultimo = self.itens.pop()
        if self.itens:
            self.itens[0] = ultimo
            indice = 0
            while True:
                esquerda = indice * 2 + 1
                direita = esquerda + 1
                maior_filho = indice
                if esquerda < len(self.itens) and self.itens[esquerda][0] > self.itens[maior_filho][0]:
                    maior_filho = esquerda
                if direita < len(self.itens) and self.itens[direita][0] > self.itens[maior_filho][0]:
                    maior_filho = direita
                if maior_filho == indice:
                    break
                self.itens[indice], self.itens[maior_filho] = self.itens[maior_filho], self.itens[indice]
                indice = maior_filho
        return maior


# O grafo guarda separadamente quem cada pessoa segue e quem a segue.
class GrafoSeguidores:
    """Grafo dirigido em listas de adjacência para usuários identificados por índice.

    Mantém arestas de saída e entrada para consultas e comunidades.
    """

    def __init__(self, ids_usuarios):
        """Cria as listas de adjacência vazias.

        Args:
            ids_usuarios: IDs na mesma ordem usada para indexar os vértices.
        """
        self.ids_usuarios = list(ids_usuarios)
        quantidade = len(self.ids_usuarios)
        self.seguidos_por_usuario = [[] for _ in range(quantidade)]
        self.seguidores_por_usuario = [[] for _ in range(quantidade)]
        self.quantidade_seguidores = [0] * quantidade

    def adicionar_conexao(self, seguidor, seguido):
        """Registra que um vértice segue outro.

        Args:
            seguidor: índice de quem segue.
            seguido: índice de quem recebe o seguidor.
        Returns:
            Não retorna valor. Custo O(1).
        """
        self.seguidos_por_usuario[seguidor].append(seguido)
        self.seguidores_por_usuario[seguido].append(seguidor)
        self.quantidade_seguidores[seguido] += 1

    # Conta candidatos de distância dois, elimina seguidos e escolhe os melhores.
    def sugerir(self, usuario, limite):
        """Seleciona candidatos a distância dois e ordena pela pontuação.

        Args:
            usuario: índice de quem receberá as sugestões.
            limite: máximo de sugestões para devolver.
        Returns:
            Lista de pares [índice do candidato, conexões em comum].
        Complexity:
            O(S + A + V log V), com S seguidos, A arestas percorridas e
            V vértices.
        """
        quantidade = len(self.ids_usuarios)
        ja_segue = [False] * quantidade
        pontuacoes = [0] * quantidade
        # Marca quem já é seguido para não recomendar novamente essas pessoas.
        for seguido in self.seguidos_por_usuario[usuario]:
            ja_segue[seguido] = True
        for seguido in self.seguidos_por_usuario[usuario]:
            for candidato in self.seguidos_por_usuario[seguido]:
                if candidato != usuario and not ja_segue[candidato]:
                    pontuacoes[candidato] += 1
        # A heap ordena candidatos pela quantidade de conexões em comum.
        heap = HeapMaxima()
        for candidato in range(quantidade):
            if pontuacoes[candidato] > 0:
                heap.inserir(pontuacoes[candidato], candidato)
        resultado = []
        while len(resultado) < limite and heap.itens:
            candidato = heap.remover_maximo()
            resultado.append([candidato[1], candidato[0]])
        return resultado

    # Percorre cada componente como não dirigido e registra também os isolados.
    def encontrar_comunidades(self):
        """Encontra componentes tratando cada conexão como não dirigida.

        Returns:
            Tupla com tamanhos decrescentes e quantidade de vértices isolados.
            A busca custa O(V + E); a ordenação custa O(C log C).
        """
        visitado = [False] * len(self.ids_usuarios)
        tamanhos = []
        isolados = 0
        for inicio in range(len(self.ids_usuarios)):
            if visitado[inicio]:
                continue
            # A fila implementa BFS; as duas listas de adjacência tornam a ligação mútua.
            fila = [inicio]
            cabeca = 0
            visitado[inicio] = True
            tamanho = 0
            while cabeca < len(fila):
                atual = fila[cabeca]
                cabeca += 1
                tamanho += 1
                for vizinho in self.seguidos_por_usuario[atual] + self.seguidores_por_usuario[atual]:
                    if not visitado[vizinho]:
                        visitado[vizinho] = True
                        fila.append(vizinho)
            if tamanho == 1 and not self.seguidos_por_usuario[inicio] and not self.seguidores_por_usuario[inicio]:
                isolados += 1
            tamanhos.append(tamanho)
        tamanhos = OrdenadorMergeSort().ordenar(tamanhos, decrescente=True)
        return tamanhos, isolados


# Cada nó representa uma data e reúne nela todos os posts daquele dia.
class NoAVLDePosts:
    """Nó da AVL com uma data, seus posts, filhos e altura."""

    def __init__(self, data_publicacao, post):
        """Cria um nó folha para a primeira publicação daquela data.

        Args:
            data_publicacao: data que identifica a posição do nó na árvore.
            post: registro do post a armazenar.
        """
        self.data_publicacao = data_publicacao
        self.posts = [post]
        self.esquerda = None
        self.direita = None
        self.altura = 1


# A árvore mantém as datas balanceadas para inserir e consultar intervalos.
class ArvoreAVLDePosts:
    """Árvore AVL de datas que mantém altura balanceada após inserções."""

    def __init__(self):
        """Cria uma árvore sem raiz."""
        self.raiz = None

    def altura(self, no):
        """Retorna a altura ou zero quando o filho não existe.

        Args:
            no: nó cuja altura será consultada.
        Returns:
            Altura inteira. Custo O(1).
        """
        return no.altura if no is not None else 0

    def atualizar_altura(self, no):
        """Recalcula a altura usando as alturas dos filhos, em O(1).

        Args:
            no: nó que será atualizado.
        """
        no.altura = 1 + max(self.altura(no.esquerda), self.altura(no.direita))

    # Reorganiza três subárvores quando o lado esquerdo ficou alto demais.
    def rotacao_direita(self, raiz):
        """Faz uma rotação simples à direita e atualiza as alturas.

        Args:
            raiz: raiz do trecho desequilibrado.
        Returns:
            Nova raiz desse trecho, em O(1).
        """
        nova_raiz = raiz.esquerda
        raiz.esquerda = nova_raiz.direita
        nova_raiz.direita = raiz
        self.atualizar_altura(raiz)
        self.atualizar_altura(nova_raiz)
        return nova_raiz

    # Reorganiza três subárvores quando o lado direito ficou alto demais.
    def rotacao_esquerda(self, raiz):
        """Faz uma rotação simples à esquerda e atualiza as alturas.

        Args:
            raiz: raiz do trecho desequilibrado.
        Returns:
            Nova raiz desse trecho, em O(1).
        """
        nova_raiz = raiz.direita
        raiz.direita = nova_raiz.esquerda
        nova_raiz.esquerda = raiz
        self.atualizar_altura(raiz)
        self.atualizar_altura(nova_raiz)
        return nova_raiz

    # Insere pela data e aplica rotações nos casos de desequilíbrio da AVL.
    def inserir(self, no, data_publicacao, post):
        """Insere um post e devolve a raiz balanceada do trecho.

        Args:
            no: raiz atual do trecho da árvore.
            data_publicacao: data usada para posicionar o post.
            post: registro completo do post.
        Returns:
            Nova raiz do trecho, em O(log D) para D datas distintas.
        """
        if no is None:
            return NoAVLDePosts(data_publicacao, post)
        if data_publicacao == no.data_publicacao:
            no.posts.append(post)
            return no
        if data_publicacao < no.data_publicacao:
            no.esquerda = self.inserir(no.esquerda, data_publicacao, post)
        else:
            no.direita = self.inserir(no.direita, data_publicacao, post)
        self.atualizar_altura(no)
        # O fator de balanceamento indica se é necessário uma rotação simples ou dupla.
        fator = self.altura(no.esquerda) - self.altura(no.direita)
        if fator > 1:
            if data_publicacao > no.esquerda.data_publicacao:
                no.esquerda = self.rotacao_esquerda(no.esquerda)
            return self.rotacao_direita(no)
        if fator < -1:
            if data_publicacao < no.direita.data_publicacao:
                no.direita = self.rotacao_direita(no.direita)
            return self.rotacao_esquerda(no)
        return no

    # Visita apenas ramos que podem conter datas dentro dos limites informados.
    def buscar_intervalo(self, no, inicio, fim, resultado):
        """Acrescenta ao resultado posts dentro do intervalo inclusivo.

        Args:
            no: raiz do trecho a consultar.
            inicio: primeira data permitida.
            fim: última data permitida.
            resultado: lista que recebe os posts encontrados.
        Returns:
            Não retorna valor. Visita os ramos possíveis e os R posts encontrados.
        Complexity:
            O(log D + R) para D datas indexadas e R posts encontrados.
        """
        if no is None:
            return
        if inicio < no.data_publicacao:
            self.buscar_intervalo(no.esquerda, inicio, fim, resultado)
        if inicio <= no.data_publicacao <= fim:
            for post in no.posts:
                resultado.append(post)
        if no.data_publicacao < fim:
            self.buscar_intervalo(no.direita, inicio, fim, resultado)


# Implementa Merge Sort próprio para ordenar dados sem usar sort da linguagem.
class OrdenadorMergeSort:
    """Ordenador próprio que divide listas e intercala os trechos ordenados."""

    # Divide a lista, ordena as partes e intercala os itens na ordem solicitada.
    def ordenar(self, itens, decrescente=False, chave=None):
        """Ordena uma cópia da lista usando Merge Sort.

        Args:
            itens: valores de entrada.
            decrescente: quando verdadeiro, intercala do maior para o menor.
            chave: função opcional que cria o valor usado na comparação.
        Returns:
            Nova lista ordenada em O(n log n), usando O(n) espaço auxiliar.
        """
        if len(itens) <= 1:
            return itens[:]
        meio = len(itens) // 2
        esquerda = self.ordenar(itens[:meio], decrescente, chave)
        direita = self.ordenar(itens[meio:], decrescente, chave)
        resultado = []
        i = j = 0
        while i < len(esquerda) and j < len(direita):
            a = chave(esquerda[i]) if chave else esquerda[i]
            b = chave(direita[j]) if chave else direita[j]
            if (a >= b) if decrescente else (a <= b):
                resultado.append(esquerda[i])
                i += 1
            else:
                resultado.append(direita[j])
                j += 1
        resultado.extend(esquerda[i:])
        resultado.extend(direita[j:])
        return resultado
