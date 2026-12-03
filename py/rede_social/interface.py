"""Interface de linha de comando para as consultas da rede social."""

import json
import sys
from datetime import date

from aedlib import carregar_dados
from .aplicacao import AplicacaoRedeSocial


AJUDA = """Uso: python py/main.py COMANDO [ARGUMENTOS] [--json]
Comandos:
  buscar @usuario
  sugerir @usuario k
  comunidades
  posts-entre AAAA-MM-DD AAAA-MM-DD
  top-seguidos k
  top-curtidos k
  ranking [--limite N]
Exemplos:
  python py/main.py buscar @henrique_nascimento
  python py/main.py sugerir @henrique_nascimento 5 --json
  python py/main.py ranking --limite 20
"""


# Confere o formato e a existência da data antes de qualquer comparação textual.
def validar_data(texto):
    """Valida uma data ISO antes de comparações textuais.

    Args:
        texto: data que deve estar no formato AAAA-MM-DD e existir no calendário.
    Returns:
        A própria data validada.
    Raises:
        ValueError: se o formato ou a data forem inválidos.
    """
    if len(texto) != 10 or texto[4] != "-" or texto[7] != "-":
        raise ValueError("Data inválida; use AAAA-MM-DD.")
    try:
        date.fromisoformat(texto)
    except ValueError as erro:
        raise ValueError("Data inválida; use AAAA-MM-DD.") from erro
    return texto


# Converte limites de consultas e impede valores inválidos ou negativos.
def converter_inteiro(texto, nome):
    """Converte um argumento para inteiro não negativo.

    Args:
        texto: valor recebido pela linha de comando.
        nome: nome do parâmetro usado na mensagem de erro.
    Returns:
        O inteiro convertido.
    Raises:
        ValueError: se o valor não for inteiro ou for negativo.
    """
    try:
        valor = int(texto)
    except ValueError as erro:
        raise ValueError(nome + " deve ser um número inteiro.") from erro
    if valor < 0:
        raise ValueError(nome + " não pode ser negativo.")
    return valor


def exibir_resultado_formatado(comando, resultado):
    """Mostra os dados de uma consulta do menu com rótulos fáceis de ler.

    Args:
        comando: nome da consulta que foi executada.
        resultado: dados devolvidos pela aplicação para essa consulta.
    Returns:
        Não devolve valor; mostra os dados no terminal.
    Complexity:
        Depende da quantidade de itens exibidos; percorre uma vez as listas
        que aparecem no resultado.
    """
    if comando == "buscar":
        usuario, nome, cadastro, seguindo, seguidores, quantidade_posts = resultado
        print("Perfil do usuário")
        print(f"  Usuário: {usuario}")
        print(f"  Nome: {nome}")
        print(f"  Cadastro: {cadastro}")
        print(f"  Seguindo: {seguindo}")
        print(f"  Seguidores: {seguidores}")
        print(f"  Posts: {quantidade_posts}")
    elif comando == "sugerir":
        print(f"Sugestões encontradas: {len(resultado)}")
        if not resultado:
            print("  Nenhuma sugestão disponível.")
        for usuario, nome, conexoes_comuns in resultado:
            print(f"  {usuario} ({nome}) — {conexoes_comuns} conexões em comum")
    elif comando == "comunidades":
        quantidade, tamanhos, isolados = resultado
        print(f"Comunidades encontradas: {quantidade}")
        print("Tamanhos (da maior para a menor): " + ", ".join(map(str, tamanhos)))
        print(f"Usuários isolados: {isolados}")
    elif comando == "posts-entre":
        quantidade, posts = resultado
        print(f"Posts encontrados: {quantidade}")
        if not posts:
            print("  Nenhum post nesse período.")
        for identificador, autor, data, curtidas, texto in posts:
            print(f"  Post {identificador} | autor ID {autor} | {data} | {curtidas} curtidas")
            print(f"    {texto}")
    elif comando == "top-seguidos":
        print(f"Usuários listados: {len(resultado)}")
        if not resultado:
            print("  Nenhum usuário para exibir.")
        for posicao, (usuario, nome, seguidores) in enumerate(resultado, start=1):
            print(f"  {posicao}. {usuario} ({nome}) — {seguidores} seguidores")
    elif comando == "top-curtidos":
        print(f"Posts listados: {len(resultado)}")
        if not resultado:
            print("  Nenhum post para exibir.")
        for posicao, (identificador, autor, data, curtidas, texto) in enumerate(resultado, start=1):
            print(f"  {posicao}. Post {identificador} | {autor} | {data} | {curtidas} curtidas")
            print(f"     {texto}")
    else:
        print(f"Usuários no ranking: {len(resultado)}")
        if not resultado:
            print("  Nenhum usuário para exibir.")
        for posicao, (engajamento, usuario, nome) in enumerate(resultado, start=1):
            print(f"  {posicao}. {usuario} ({nome}) — engajamento {engajamento}")


# Interpreta o comando, chama a operação adequada e imprime texto ou JSON.
def executar_comando(argumentos, aplicacao=None, exibir_detalhado=False):
    """Valida argumentos, executa uma consulta e imprime o resultado.

    Args:
        argumentos: comando e parâmetros, normalmente recebidos de sys.argv.
        aplicacao: aplicação já carregada; se omitida, os CSVs são carregados.
        exibir_detalhado: usa rótulos do menu em vez da saída simples/JSON.
    Returns:
        Código 0 em caso de sucesso.
    Raises:
        ValueError: para comando, parâmetro ou usuário inválido.
    """
    json_saida = "--json" in argumentos
    argumentos = [item for item in argumentos if item != "--json"]
    if not argumentos or argumentos[0] in ("ajuda", "--help", "-h"):
        print(AJUDA)
        return 0

    # Carrega os dados somente quando a chamada ainda não tem aplicação pronta.
    if aplicacao is None:
        usuarios, conexoes, posts = carregar_dados()
        aplicacao = AplicacaoRedeSocial(usuarios, conexoes, posts)
    comando = argumentos[0].lower()
    parametros = argumentos[1:]

    if comando == "buscar" and len(parametros) == 1:
        resultado = aplicacao.buscar_usuario(parametros[0])
        if resultado is None:
            raise ValueError("Usuário não encontrado: " + parametros[0])
    elif comando == "sugerir" and len(parametros) == 2:
        resultado = aplicacao.sugerir_usuarios(parametros[0], converter_inteiro(parametros[1], "k"))
    elif comando == "comunidades" and not parametros:
        resultado = aplicacao.listar_comunidades()
    elif comando == "posts-entre" and len(parametros) == 2:
        inicio = validar_data(parametros[0])
        fim = validar_data(parametros[1])
        resultado = aplicacao.buscar_posts_por_periodo(inicio, fim)
    elif comando == "top-seguidos" and len(parametros) == 1:
        resultado = aplicacao.listar_mais_seguidos(converter_inteiro(parametros[0], "k"))
    elif comando == "top-curtidos" and len(parametros) == 1:
        resultado = aplicacao.listar_posts_mais_curtidos(converter_inteiro(parametros[0], "k"))
    elif comando == "ranking":
        if not parametros:
            limite = 20
        elif len(parametros) == 2 and parametros[0] == "--limite":
            limite = converter_inteiro(parametros[1], "limite")
        elif len(parametros) == 1:
            limite = converter_inteiro(parametros[0], "limite")
        else:
            print(AJUDA, file=sys.stderr)
            raise ValueError("Use ranking ou ranking --limite N.")
        resultado = aplicacao.gerar_ranking(limite)
    else:
        print(AJUDA, file=sys.stderr)
        raise ValueError("Comando ou quantidade de parâmetros inválida.")

    # A CLI mantém sua saída simples ou JSON; o menu usa rótulos explicativos.
    if exibir_detalhado:
        exibir_resultado_formatado(comando, resultado)
    elif json_saida:
        print(json.dumps(resultado, ensure_ascii=False))
    else:
        print(resultado)
    return 0


# Exibe as opções, converte a escolha em argumentos e reaproveita a aplicação.
def iniciar_menu():
    """Mostra o menu interativo e reutiliza os índices entre consultas.

    """
    usuarios, conexoes, posts = carregar_dados()
    aplicacao = AplicacaoRedeSocial(usuarios, conexoes, posts)
    opcoes = (
        "1. Buscar usuário",
        "2. Sugerir usuários",
        "3. Mostrar comunidades",
        "4. Buscar posts por período",
        "5. Top usuários com mais seguidores",
        "6. Top posts com mais curtidas",
        "7. Mostrar ranking",
    )

    while True:
        # Evita códigos ANSI que apareciam como texto em terminais integrados.
        print()
        print("-" * 48)
        print("+----------------------------------------------+")
        print("|          Rede Social - Menu Principal        |")
        print("+----------------------------------------------+")
        for descricao in opcoes:
            print(descricao)
        print("0. Finalizar programa")

        opcao = input("\nEscolha uma opção: ").strip()
        if opcao == "0":
            print("Fim do programa.")
            return 0
        if opcao not in ("1", "2", "3", "4", "5", "6", "7"):
            print("Opção inválida.")
            input("\nPressione somente Enter para voltar ao menu...")
            continue

        if opcao == "1":
            argumentos = ["buscar", input("Nome de usuário (ex.: @ana): ").strip()]
        elif opcao == "2":
            usuario = input("Nome de usuário (ex.: @ana): ").strip()
            limite = input("Quantidade de sugestões: ").strip()
            argumentos = ["sugerir", usuario, limite]
        elif opcao == "3":
            argumentos = ["comunidades"]
        elif opcao == "4":
            inicio = input("Data inicial (AAAA-MM-DD): ").strip()
            fim = input("Data final (AAAA-MM-DD): ").strip()
            argumentos = ["posts-entre", inicio, fim]
        elif opcao == "5":
            limite = input("Quantidade de usuários: ").strip()
            argumentos = ["top-seguidos", limite]
        elif opcao == "6":
            limite = input("Quantidade de posts: ").strip()
            argumentos = ["top-curtidos", limite]
        else:
            limite = input("Limite do ranking (Enter para 20): ").strip()
            argumentos = ["ranking"]
            if limite:
                argumentos.extend(["--limite", limite])

        try:
            executar_comando(argumentos, aplicacao, exibir_detalhado=True)
        except ValueError as erro:
            print("Erro: " + str(erro))
        input("\nPressione somente Enter para voltar ao menu...")


# Decide entre o menu interativo e o modo de comando e retorna o status final.
def iniciar_interface():
    """Escolhe o menu ou a CLI e converte erros de entrada em status 1.

    Returns:
        Código de saída 0 para sucesso e 1 para erro de comando ou parâmetro.

    """
    if not sys.argv[1:]:
        try:
            return iniciar_menu()
        except (EOFError, KeyboardInterrupt):
            print("\nPrograma finalizado.")
            return 0
    try:
        return executar_comando(sys.argv[1:])
    except ValueError as erro:
        print("Erro: " + str(erro), file=sys.stderr)
        return 1
