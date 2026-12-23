# Ponto Ahgora

Ferramenta do TI para cadastrar o "Meu Registro de Ponto" (Ahgora) dos servidores:
busca pelo nome, cria o dispositivo (sempre com confirmação) e copia a mensagem pronta do WhatsApp.

| Pasta | O que é |
|---|---|
| `linux/` | versão Linux (Zorin/Ubuntu). Instalar: botão direito em `instalar.sh` > Executar como programa |
| `windows/` | versão Windows (gera o `PontoAhgora.exe`) |

## Baixar
Página **Releases** (à direita): `ponto-ahgora-linux.zip` (Linux) ou `PontoAhgora-equipe.zip` (Windows: extrair e rodar `Instalar.bat`).

## Atualização automática
Ao abrir, a ferramenta pergunta ao GitHub se há versão nova e, se houver, mostra um aviso com
"Atualizar agora". Ela troca só o programa: login, mensagens e `.env` ficam no computador.

### Repositório privado: chave de leitura em cada computador
Como o repositório é privado, cada computador precisa de uma chave **só de leitura** para baixar versões:
1. GitHub > Settings > Developer settings > *Fine-grained tokens* > Generate new token.
2. Repository access: **só** `ponto-ahgora`. Permissions: **Contents: Read-only** (nada mais). Validade: até 1 ano.
3. Coloque no `.env` da ferramenta (Linux: `~/PontoAhgora/.env`; Windows: `.env` ao lado do `PontoAhgora.exe`):
   `ATUALIZACAO_TOKEN=github_pat_...`
Sem a chave a ferramenta funciona normal, só não se atualiza sozinha. Nunca coloque a chave no código.

## Publicar uma versão nova
1. Aumente `VERSAO` em `linux/ahgora/versao.py` **e** `windows/ahgora/versao.py` (ex.: `1.1.0`).
2. No GitHub: aba **Actions** > **Publicar versão** > **Run workflow**. Digite a versão (`1.1.0`) e o que mudou
   (itens separados por `;`). Também funciona criando a tag: `git tag -a v1.1.0 -m "..."` + `git push --tags`.
3. O GitHub monta o pacote do Linux e o `.exe` do Windows sozinho (uns 10 minutos) e publica em Releases.

## Segurança
Nada de senha, cookie ou dado de servidor vai para cá (veja `.gitignore`): o login do Ahgora fica
em cada computador, e a senha no chaveiro do sistema.
