"""Comparação de nomes: o coração da etapa (b).

Tudo aqui roda na memória: a lista de funcionários nunca é gravada em disco.
"""
import re
import unicodedata
from difflib import SequenceMatcher

SIMILARIDADE_MINIMA = 0.88  # 0 a 1: quão parecidos dois nomes precisam ser
MAX_PARECIDOS = 15

# " - " separa partes do nome do dispositivo: "NOME - Ahgora Multi", "123 - NOME"
SEPARADOR = re.compile(r"\s+[-–—]\s+")
# Palavras que o RH costuma pôr no nome do DISPOSITIVO e não fazem parte do nome da pessoa
PALAVRAS_DE_DISPOSITIVO = {"AHGORA", "MULTI", "MRP", "MEU", "REGISTRO", "DE", "PONTO",
                           "DISPOSITIVO", "CELULAR", "APP"}


def normalizar(nome):
    """'  Júlia   Alves-Gonçalves ' -> 'JULIA ALVES GONCALVES'

    1. NFKD separa a letra do acento ('ú' vira 'u' + '´')
    2. jogamos fora os acentos (categoria 'Mn' = marca combinante)
    3. troca o que não é letra/número por espaço e junta espaços repetidos
    """
    sem_acento = "".join(c for c in unicodedata.normalize("NFKD", str(nome))
                         if unicodedata.category(c) != "Mn")
    so_letras = re.sub(r"[^A-Za-z0-9]+", " ", sem_acento)
    return " ".join(so_letras.upper().split())


def similaridade(a, b):
    return SequenceMatcher(None, a, b).ratio()


def buscar(nome_digitado, funcionarios):
    """Devolve (exatos, parecidos).

    exatos    -> nome igual depois de normalizar
    parecidos -> nomes que podem ser a mesma pessoa:
       * todas as palavras digitadas aparecem no nome  ("Julia Alves" em "Julia Alves Goncalves")
       * todas as palavras do nome aparecem no digitado (servidor mandou um sobrenome a mais)
       * erro de digitação (similaridade >= SIMILARIDADE_MINIMA)
    """
    alvo = normalizar(limpar_texto_busca(nome_digitado))
    palavras = alvo.split()
    if len(palavras) < 2:
        return [], []  # com 1 palavra só daria centenas de resultados

    exatos, parecidos = [], []
    for f in funcionarios:
        n = normalizar(f.nome)
        if n == alvo:
            exatos.append(f)
            continue
        palavras_n = n.split()
        contem = all(p in palavras_n for p in palavras)
        contido = len(palavras_n) >= 2 and all(p in palavras for p in palavras_n)
        sim = similaridade(alvo, n)
        if contem or contido or sim >= SIMILARIDADE_MINIMA:
            parecidos.append((sim, f))

    parecidos.sort(key=lambda par: par[0], reverse=True)
    return exatos, [f for _, f in parecidos[:MAX_PARECIDOS]]


def _parte_inutil(parte):
    """Parte do texto que é só número ou só palavras de dispositivo ("Ahgora Multi")."""
    palavras = normalizar(re.sub(r"\d+", " ", parte)).split()
    return not palavras or all(p in PALAVRAS_DE_DISPOSITIVO for p in palavras)


def limpar_texto_busca(texto):
    """Se colarem o nome do dispositivo na busca, tira o '- Ahgora Multi' e números.

    'RONALDY LEAL CORREA - Ahgora Multi' -> 'RONALDY LEAL CORREA'
    """
    partes = [p for p in SEPARADOR.split(str(texto)) if p.strip()]
    uteis = [p for p in partes if not _parte_inutil(p)]
    return " ".join(uteis) if uteis else str(texto)


def nomes_possiveis(nome_dispositivo):
    """Os 'nomes de pessoa' que um nome de dispositivo pode representar.

    'RONALDY LEAL CORREA - Ahgora Multi' -> {'RONALDY LEAL CORREA AHGORA MULTI', 'RONALDY LEAL CORREA'}
    'CARLA NUNES 99'                     -> {'CARLA NUNES'}
    Números são ignorados (tem gente que escreve a matrícula no nome).
    """
    partes = [p for p in SEPARADOR.split(str(nome_dispositivo)) if p.strip()]
    candidatos = {str(nome_dispositivo), limpar_texto_busca(nome_dispositivo)}
    if partes:
        candidatos |= {partes[0], partes[-1]}
    return {normalizar(re.sub(r"\d+", " ", c)) for c in candidatos} - {""}


def dispositivos_de(funcionario, dispositivos):
    """CANDIDATOS a dispositivo dessa pessoa, olhando só a lista (nome e matrícula).

    Quem confirma de verdade é servico.dispositivos_confirmados(), que abre os
    detalhes de cada candidato (arquivado? vinculado a essa matrícula?).
    """
    nome = normalizar(funcionario.nome)
    return [d for d in dispositivos
            if (d.matricula and d.matricula == funcionario.matricula)
            or nome in nomes_possiveis(d.nome)]
