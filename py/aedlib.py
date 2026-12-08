
import os

_RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def ler_csv(nome):

    with open(os.path.join(_RAIZ, nome), encoding="utf-8") as arquivo:
        linhas = arquivo.read().splitlines()
    return [linha.split(";") for linha in linhas[1:] if linha]


def carregar_dados():

    return (ler_csv("usuarios.csv"),
            ler_csv("seguidores.csv"),
            ler_csv("posts.csv"))
