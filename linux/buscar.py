"""ETAPA (b): buscar funcionário (só LEITURA, não cria nada).

Uso:  python buscar.py "Nome Completo do Servidor"
"""
import sys
import time

from ahgora.busca import buscar, dispositivos_de
from ahgora.cliente import ClienteAhgora, ErroAhgora


def mostrar(f, dispositivos):
    print(f"   • {f.nome}  |  matrícula {f.matricula}")
    meus = dispositivos_de(f, dispositivos)
    if not meus:
        print("       sem dispositivo")
    for d in meus:
        ativ = d.data_ativacao if d.data_ativacao not in ("", "-") else "nunca ativado"
        print(f"       ⚠️  JÁ TEM dispositivo: \"{d.rotulo}\" | status: {d.status} | "
              f"cadastro: {d.data_cadastro} | ativação: {ativ} | chave: {d.chave}")


def main():
    if len(sys.argv) < 2:
        print('Uso: python buscar.py "Nome Completo"')
        return 2
    nome = " ".join(sys.argv[1:])

    try:
        inicio = time.time()
        cliente = ClienteAhgora()
        funcionarios = cliente.listar_funcionarios()
        dispositivos = cliente.listar_dispositivos()
        print(f"(baixei {len(funcionarios)} funcionários e {len(dispositivos)} "
              f"dispositivos em {time.time() - inicio:.1f}s)\n")
    except ErroAhgora as erro:
        print(f"❌ {erro}")
        return 1

    exatos, parecidos = buscar(nome, funcionarios)

    if not exatos and not parecidos:
        print("🔎 NÃO ENCONTRADO. (Aqui a ferramenta vai mostrar a mensagem do RH.)")
        return 0
    if len(exatos) == 1 and not parecidos:
        print("✅ ENCONTRADO (1 resultado):")
        mostrar(exatos[0], dispositivos)
        return 0

    print("🤔 MAIS DE UMA OPÇÃO, você vai escolher:")
    if exatos:
        print(" Nome exatamente igual:")
        for f in exatos:
            mostrar(f, dispositivos)
    if parecidos:
        print(" Nomes parecidos:")
        for f in parecidos:
            mostrar(f, dispositivos)
    return 0


if __name__ == "__main__":
    sys.exit(main())
