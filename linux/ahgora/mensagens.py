"""Textos das mensagens prontas.

Os textos PADRÃO ficam no config.toml (vem no zip de cada versão).
O que você edita pela tela "Mensagens" fica em personalizado/mensagens.json,
que NÃO vem no zip: atualizar a ferramenta não apaga suas mensagens.
"""
import json
import os
import string

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib

from . import config

ARQ_PERSONALIZADO = config.RAIZ / "personalizado" / "mensagens.json"

COLETIVO_PADRAO = """My Ahgora - Multi
Dispositivo: {nome_dispositivo}
Código da Empresa : a255599
Código de Ativação: {chave}

Colaboradores autorizados ({quantidade}):
{lista}"""

# Cada modelo: título na tela, campos que ele aceita e os que são obrigatórios
MODELOS = {
    "dispositivo_criado": {"titulo": "Dispositivo criado",
                           "campos": ["matricula", "chave", "senha"], "obrigatorios": ["matricula", "chave"]},
    "senha_alterada": {"titulo": "Senha já trocada", "campos": [], "obrigatorios": []},
    "nao_encontrado": {"titulo": "Não encontrado", "campos": [], "obrigatorios": []},
    "dispositivo_coletivo": {"titulo": "Coletivo",
                             "campos": ["nome_dispositivo", "chave", "quantidade", "lista"],
                             "obrigatorios": ["chave"]},
}
SENHA_ALTERADA_PADRAO = "a mesma que você já usa (você já trocou a senha padrão)"
EXEMPLO = {"matricula": "3001", "chave": "kfnn5g4", "senha": config.SENHA_PADRAO, "nome_dispositivo": "CEI PADRE AUGUSTINHO",
           "quantidade": "2", "lista": "• MARIA CLARA NUNES – 3001\n• BEATRIZ ROCHA – 3002"}


class MensagemInvalida(ValueError):
    pass


def _padroes():
    with open(config.ARQ_MENSAGENS, "rb") as f:
        dados = tomllib.load(f).get("mensagens", {})
    dados.setdefault("dispositivo_coletivo", COLETIVO_PADRAO)
    dados.setdefault("senha_alterada", SENHA_ALTERADA_PADRAO)
    return {k: str(v).strip() for k, v in dados.items()}


def _personalizados():
    try:
        with open(ARQ_PERSONALIZADO, encoding="utf-8") as f:
            dados = json.load(f)
        return {k: v for k, v in dados.items() if k in MODELOS and isinstance(v, str)}
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        return {}  # arquivo estragado: volta pros padrões em vez de travar


def _textos():
    # Lê a cada uso: o que você salvar vale na hora, sem reiniciar.
    return {**_padroes(), **_personalizados()}


def validar(chave, texto):
    """Confere se o texto é usável antes de salvar."""
    if chave not in MODELOS:
        raise MensagemInvalida("Modelo desconhecido.")
    texto = str(texto).strip()
    if not texto:
        raise MensagemInvalida("A mensagem não pode ficar vazia.")
    if len(texto) > 4000:
        raise MensagemInvalida("Mensagem longa demais.")
    if not MODELOS[chave]["campos"]:
        return texto  # esse texto não tem campos: vai como está
    usados = set()
    try:
        for _, campo, _, _ in string.Formatter().parse(texto):
            if campo is not None:
                usados.add(campo)
    except ValueError:
        raise MensagemInvalida("Tem uma chave { ou } sobrando no texto.")
    desconhecidos = usados - set(MODELOS[chave]["campos"])
    if desconhecidos:
        raise MensagemInvalida(f"O campo {{{sorted(desconhecidos)[0]}}} não existe nessa mensagem.")
    faltando = [c for c in MODELOS[chave]["obrigatorios"] if c not in usados]
    if faltando:
        raise MensagemInvalida(f"A mensagem precisa ter o campo {{{faltando[0]}}}.")
    return texto


def listar():
    textos, padroes = _textos(), _padroes()
    return {chave: {"titulo": m["titulo"], "campos": m["campos"], "texto": textos[chave],
                    "padrao": padroes[chave]} for chave, m in MODELOS.items()}


def salvar(chave, texto):
    texto = validar(chave, texto)
    dados = _personalizados()
    if texto == _padroes()[chave]:
        dados.pop(chave, None)  # igual ao padrão: não precisa guardar
    else:
        dados[chave] = texto
    ARQ_PERSONALIZADO.parent.mkdir(exist_ok=True)
    temporario = ARQ_PERSONALIZADO.with_suffix(".tmp")
    with open(temporario, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    os.replace(temporario, ARQ_PERSONALIZADO)  # troca de uma vez: nunca fica pela metade
    return texto


def nao_encontrado():
    return _textos()["nao_encontrado"]


def dispositivo_criado(matricula, chave, senha=None):
    """senha: 'alterada' troca a senha padrão pelo texto "Senha já trocada"; qualquer outro
    valor (padrão ou não deu pra saber) mantém a senha padrão, como sempre foi."""
    if not matricula or not chave:
        # Regra de ouro: nunca montar mensagem com dado faltando
        raise ValueError("matrícula ou chave vazia")
    textos = _textos()
    modelo = textos["dispositivo_criado"]
    texto_senha = textos["senha_alterada"] if senha == "alterada" else config.SENHA_PADRAO
    if senha == "alterada" and "{senha}" not in modelo:
        # mensagem antiga, com a senha escrita direto no texto
        modelo = modelo.replace(config.SENHA_PADRAO, texto_senha.replace("{", "{{").replace("}", "}}"))
    return modelo.format(matricula=matricula, chave=chave, senha=texto_senha)


def dispositivo_coletivo(nome_dispositivo, chave, pessoas):
    if not nome_dispositivo or not chave or not pessoas:
        raise ValueError("dados do coletivo incompletos")
    lista = "\n".join(f"• {p.nome} – {p.matricula}" for p in pessoas)
    return _textos()["dispositivo_coletivo"].format(nome_dispositivo=nome_dispositivo, chave=chave,
                                                    quantidade=len(pessoas), lista=lista)
