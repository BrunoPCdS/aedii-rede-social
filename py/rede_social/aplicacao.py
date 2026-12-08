"""Montagem dos índices e operações de consulta da rede social."""

from .estruturas import (
    ArvoreAVLDePosts,
    GrafoSeguidores,
    HeapMaxima,
    OrdenadorMergeSort,
    TabelaHash,
)


# Esta classe liga os dados carregados às estruturas e às consultas do programa.
class AplicacaoRedeSocial:
    """Coordena os dados carregados, os índices e as consultas da rede social."""

    # Monta índices e estruturas uma vez para que as consultas possam reutilizá-los.
    def __init__(self, usuarios, conexoes, posts):
        """Prepara as estruturas que serão usadas nas consultas.

        Args:
            usuarios: lista de registros dos usuários.
            conexoes: lista de relações; cada uma informa quem segue quem.
            posts: lista de registros das publicações.
        Returns:
            Não retorna valor. Guarda os dados organizados para as consultas.
        Complexity:
            Em média, O(n + E + P log D): percorre usuários e conexões e
            insere os posts na árvore AVL, que tem D datas diferentes.
        """
        self.usuarios = usuarios
        self.conexoes = conexoes
        self.posts = posts
        self.tabela_usuarios = TabelaHash()
        self.tabela_ids = TabelaHash()
        ids = []
        self.posts_por_usuario = [0] * len(usuarios)
        self.curtidas_por_usuario = [0] * len(usuarios)
        self.indice_por_id = TabelaHash()

        # Registra os usuários nas tabelas hash e associa cada ID à posição nas listas.
        for indice, usuario in enumerate(usuarios):
            id_usuario = int(usuario[0])
            ids.append(id_usuario)
            self.tabela_usuarios.inserir(usuario[1], usuario)
            self.tabela_ids.inserir(id_usuario, usuario)
            self.indice_por_id.inserir(id_usuario, indice)

        # Converte IDs das conexões em posições e monta as listas de adjacência do grafo.
        self.grafo = GrafoSeguidores(ids)
        for conexao in conexoes:
            indice_seguidor = self.indice_por_id.buscar(int(conexao[0]))
            indice_seguido = self.indice_por_id.buscar(int(conexao[1]))
            if indice_seguidor is not None and indice_seguido is not None:
                self.grafo.adicionar_conexao(indice_seguidor, indice_seguido)

        # Indexa posts pela data na AVL e acumula as estatísticas usadas no ranking.
        self.arvore_posts = ArvoreAVLDePosts()
        for post in posts:
            indice = self.indice_por_id.buscar(int(post[1]))
            if indice is not None:
                self.posts_por_usuario[indice] += 1
                self.curtidas_por_usuario[indice] += int(post[3])
            self.arvore_posts.raiz = self.arvore_posts.inserir(
                self.arvore_posts.raiz, post[2], post
            )

    # Consulta a tabela hash e combina o perfil com contagens do grafo e dos posts.
    def buscar_usuario(self, nome_usuario):
        """Procura um usuário e devolve seu perfil com algumas contagens.

        Args:
            nome_usuario: @usuario que será procurado.
        Returns:
            Lista [@usuario, nome, cadastro, seguidos, seguidores, posts],
            ou None se esse usuário não estiver cadastrado.
        Complexity:
            As buscas nas tabelas hash são O(1) em média, além do tempo para
            calcular o índice da chave.
        """
        usuario = self.tabela_usuarios.buscar(nome_usuario)
        if usuario is None:
            return None
        indice = self.indice_por_id.buscar(int(usuario[0]))
        return [
            usuario[1], usuario[2], usuario[3],
            len(self.grafo.seguidos_por_usuario[indice]),
            self.grafo.quantidade_seguidores[indice],
            self.posts_por_usuario[indice],
        ]

    # Verifica o usuário, pede sugestões ao grafo e transforma índices em perfis.
    def sugerir_usuarios(self, nome_usuario, limite):
        """Sugere usuários que a pessoa ainda não segue.

        Args:
            nome_usuario: @usuario para quem serão feitas as sugestões.
            limite: máximo de sugestões que serão devolvidas.
        Returns:
            Lista de [@usuario, nome, conexões em comum], da maior pontuação
            para a menor.
        Raises:
            ValueError: se não houver um usuário com esse @usuario.
        Complexity:
            O(S + A + n log n), onde S é quantas contas a pessoa segue,
            A é quantas conexões são percorridas e n é o total de usuários.
        """
        usuario = self.tabela_usuarios.buscar(nome_usuario)
        if usuario is None:
            raise ValueError("Usuário não encontrado: " + nome_usuario)
        indice = self.indice_por_id.buscar(int(usuario[0]))
        itens = self.grafo.sugerir(indice, limite)
        resultado = []
        for indice_candidato, pontuacao in itens:
            registro = self.usuarios[indice_candidato]
            resultado.append([registro[1], registro[2], pontuacao])
        return resultado

    # Devolve o total de componentes, seus tamanhos e a quantidade de isolados.
    def listar_comunidades(self):
        """Agrupa usuários conectados, sem considerar a direção das relações.

        Returns:
            Lista [quantidade de comunidades, tamanhos do maior para o menor,
            quantidade de usuários isolados].
        Complexity:
            O(n + E + C log C): a busca percorre usuários e conexões, depois
            ordena os tamanhos das C comunidades.
        """
        tamanhos, isolados = self.grafo.encontrar_comunidades()
        return [len(tamanhos), tamanhos, isolados]

    # Valida a ordem das datas e consulta apenas o intervalo correspondente na AVL.
    def buscar_posts_por_periodo(self, inicio, fim):
        """Procura publicações entre duas datas, incluindo os limites.

        Args:
            inicio: primeira data permitida, no formato AAAA-MM-DD.
            fim: última data permitida, no formato AAAA-MM-DD.
        Returns:
            Lista [quantidade encontrada, registros dos posts], em ordem de
            data.
        Raises:
            ValueError: se inicio vier depois de fim.
        Complexity:
            O(log D + R), onde D é o número de datas na árvore e R é o
            número de posts encontrados.
        """
        if inicio > fim:
            raise ValueError("A data inicial deve ser menor ou igual à final.")
        resultado = []
        self.arvore_posts.buscar_intervalo(self.arvore_posts.raiz, inicio, fim, resultado)
        return [len(resultado), resultado]

    # Usa a heap de máximo para retirar usuários pela contagem de seguidores.
    def listar_mais_seguidos(self, limite):
        """Lista primeiro os usuários que têm mais seguidores.

        Args:
            limite: máximo de usuários que serão listados.
        Returns:
            Lista de [@usuario, nome, número de seguidores].
        Complexity:
            O(n log n + k log n), onde n é o total de usuários e k é quantos
            serão devolvidos.
        """
        heap = HeapMaxima()
        for indice, usuario in enumerate(self.usuarios):
            heap.inserir(self.grafo.quantidade_seguidores[indice], usuario)
        resultado = []
        while len(resultado) < limite and heap.itens:
            entrada = heap.remover_maximo()
            usuario = entrada[1]
            resultado.append([usuario[1], usuario[2], entrada[0]])
        return resultado

    # Usa a heap para selecionar posts por curtidas e acrescenta o nome do autor.
    def listar_posts_mais_curtidos(self, limite):
        """Lista primeiro as publicações que têm mais curtidas.

        Args:
            limite: máximo de publicações que serão listadas.
        Returns:
            Lista de [id, @autor, data, curtidas, texto].
        Complexity:
            O(P log P + k log P), onde P é o total de posts e k é quantos
            serão devolvidos.
        """
        heap = HeapMaxima()
        for post in self.posts:
            heap.inserir(int(post[3]), post)
        resultado = []
        while len(resultado) < limite and heap.itens:
            post = heap.remover_maximo()[1]
            autor = self.tabela_ids.buscar(int(post[1]))
            nome_autor = autor[1] if autor is not None else "desconhecido"
            resultado.append([post[0], nome_autor, post[2], int(post[3]), post[4]])
        return resultado

    # Calcula engajamento e ordena por pontuação e nome usando o Merge Sort próprio.
    def gerar_ranking(self, limite=20):
        """Monta o ranking de engajamento dos usuários.

        Args:
            limite: máximo de posições no resultado; o padrão é 20.
        Returns:
            Lista de [engajamento, @usuario, nome], do maior engajamento
            para o menor. Em caso de empate, usa o @usuario.
        Complexity:
            O(n log n), onde n é o total de usuários, por causa da ordenação.
        """
        ranking = []
        for indice, usuario in enumerate(self.usuarios):
            engajamento = self.grafo.quantidade_seguidores[indice] * 2 + self.curtidas_por_usuario[indice]
            ranking.append([engajamento, usuario[1], usuario[2]])
        ranking = OrdenadorMergeSort().ordenar(
            ranking, chave=lambda item: (-item[0], item[1])
        )
        return ranking[:limite]

    # Devolve o número de contas seguidas ou informa quando o usuário não existe.
    def contar_seguidos(self, nome_usuario):
        """Conta quantas contas são seguidas por esse usuário.

        Args:
            nome_usuario: @usuario que será procurado.
        Returns:
            Quantidade de contas que ele segue.
        Raises:
            ValueError: se não houver um usuário com esse @usuario.
        Complexity:
            A busca na tabela hash é O(1) em média, além do tempo para
            calcular o índice da chave.
        """
        registro = self.tabela_usuarios.buscar(nome_usuario)
        if registro is None:
            raise ValueError("Usuário não encontrado: " + nome_usuario)
        indice = self.indice_por_id.buscar(int(registro[0]))
        return len(self.grafo.seguidos_por_usuario[indice])
