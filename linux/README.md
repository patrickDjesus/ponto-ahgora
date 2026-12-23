# Ponto Ahgora

Você digita o nome do servidor e a ferramenta devolve a mensagem pronta pro WhatsApp:
- **Sugestões enquanto digita** (Individual e Coletivo): a partir de 2 letras aparecem os nomes do Ahgora;
  escolher um (clique ou setas + Enter) já pesquisa e abre a pessoa certa, mesmo com homônimo.
- **Não encontrado** → mensagem do RH, com botão Copiar.
- **Já tem dispositivo** → mensagem com a chave que ele já tem.
- **Senha**: a ferramenta olha na ficha (só lendo) se a pessoa ainda usa a senha padrão. Se já trocou, a
  mensagem sai com o texto de "Senha já trocada" (editável em Configurações > Mensagens) no lugar da senha.
- **Não tem dispositivo** → botão "Criar dispositivo" (pede confirmação), cria e **já copia** a mensagem.
- **Mais de uma pessoa parecida** → lista para você escolher.
- **Dispositivo com problema** → "Criar novo e arquivar o antigo": cria o novo, confere e só depois arquiva o antigo.
- **Aba Coletivo (CEI / escola)** → um dispositivo para vários servidores; dá para colar a lista de nomes de uma vez.
  - Já abre com a **lista de locais do Ahgora** (CEI, escola, creche, tablet, rua…), separada por tipo.
    Digitar "CEI" mostra todos os CEI. A lista vem do próprio Ahgora, então todo computador vê a mesma
    (botão **Atualizar** para ver na hora o que outra pessoa mudou).
  - Clicar num local abre para **editar**: carrega quem já está, dá para adicionar/tirar gente e salvar
    (a chave continua a mesma; antes de salvar mostra quem entra e quem sai).
  - Em "Adicionar servidor", as **sugestões** aparecem a partir do primeiro nome (setas + Enter, ou clique).
  - Clicar num servidor de "No dispositivo" mostra o **crachá com o rosto** dele (setas passam para o próximo).

## Instalar (ou atualizar): 1 clique

1. Extraia o zip.
2. Botão direito em **`instalar.sh`** > **"Executar como programa"**.
3. Espere o "✅ Pronto!" (na 1ª vez leva alguns minutos). A ferramenta já abre sozinha.

Ele instala em `~/PontoAhgora`, cria o ícone **Ponto Ahgora** na Área de Trabalho e no menu,
e depois a pasta baixada pode ser apagada. Se faltar um pacote do sistema, ele pede a senha
do computador uma vez.
Para **atualizar**, é o mesmo passo com o zip novo: login, mensagens e `.env` são mantidos.

## Usar no dia a dia

Clique no ícone **Ponto Ahgora**. Clicar de novo só reabre a janela.
A ferramenta se desliga sozinha depois de 4 horas sem uso (mude com `HORAS_SEM_USO` no `.env`).

## Modo teste (vem DESLIGADO)

Para treinar sem mexer em ninguém, coloque `MODO_TESTE=1` no `.env`: a ferramenta cria o
dispositivo com o nome **"Teste"** e mostra um botão para arquivá-lo. Para voltar ao normal,
`MODO_TESTE=0`. Depois de mudar, feche a ferramenta e abra de novo.

## Instalação manual (só se o instalar.sh não der)

```bash
sudo apt install python3-venv
```

```bash
python3 -m venv .venv
```

```bash
.venv/bin/pip install -r requirements.txt
```

```bash
.venv/bin/playwright install chromium
```

```bash
cp .env.example .env
```

```bash
./instalar_atalho.sh
```

## Configurações

Aba **Configurações** da ferramenta:
- **Mensagens**: textos do WhatsApp. O que você salva fica em `personalizado/mensagens.json`
  (não é apagado ao atualizar). Os padrões ficam no `config.toml`.
- **Login do Ahgora**: usuário, código da empresa e senha, usados para PREENCHER o login
  quando a sessão expira. A senha fica no chaveiro do sistema (GNOME Keyring), nunca em arquivo.
  Quando a senha do Ahgora mudar, troque ali.

### Descobrir uma função nova do Ahgora sem mexer em nada

`.venv/bin/python explorar_seguro.py` abre o Ahgora já logado, no modo NAVEGAR (o site funciona normal; só pedidos com cara de perigo são barrados). Antes de clicar em resetar, digite `t` + ENTER no terminal (modo TRAVADO);
tudo que **altera** (resetar face, resetar senha…) é **gravado e bloqueado**: nunca chega no Ahgora.
Pode clicar no seu próprio cadastro sem medo. No fim, aperte ENTER e mande o arquivo `logs/seguro_*.jsonl`
(não tem foto nem senha). Se "ver a face" for bloqueado também, rode de novo com
`LIBERAR=palavra-do-endereço .venv/bin/python explorar_seguro.py` para liberar só essa leitura.

### Velocidade das animações

Um número só controla todas (crachá, carimbo, cascatas, abas): `--t` no começo de
`static/estilo.css`. `1` = rápido, `1.8` = o padrão, `2.5` = bem lento. Salve e recarregue a janela.
Se o sistema estiver com "reduzir movimento" ligado, nada se mexe.

## Arquivos

| Arquivo | Para que serve |
|---|---|
| `app.py` + `static/` (`index.html`, `estilo.css`, `app.js`) | a página |
| `ahgora/servico.py` | as regras (buscar, criar, conferir) |
| `ahgora/cliente.py` | conversa com o Ahgora (rotas internas, via `requests`) |
| `ahgora/ficha.py` | ver/resetar a face e achar o link da ficha (senha e My Ahgora abrem no navegador) |
| `ahgora/busca.py` | comparação de nomes (acento, espaços, parecidos) |
| `instalar.sh` | instala/atualiza tudo com 1 clique |
| `entrar.py` | abre o navegador para login e salva a sessão |
| `buscar.py`, `checar_sessao.py`, `explorar.py` | ferramentas de teste e diagnóstico |
| `checar_senha.py` | só lê: mostra se dá para saber pela ficha se a senha ainda é a padrão (sem mostrar valores) |
| `checar_reset.py` | TESTE SEM SALVAR: simula o reset de senha na ficha e mostra o que o Ahgora receberia (só nomes de campos) |

## Arquivos sensíveis (nunca vão pro git)
- `.env`: configs
- `sessao/`: seus cookies do Ahgora (quem tiver esse arquivo entra como você)
- `logs/`: só eventos e erros, sem nomes nem matrículas
