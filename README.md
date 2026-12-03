# Sistema de Estoque Distribuído

Sistema distribuído de gerenciamento de estoque com dados persistentes e servidor RPC, desenvolvido para a disciplina de **Sistemas Distribuídos**.

O servidor expõe operações de estoque via **XML-RPC** (sobre HTTP) e armazena os dados em **SQLite**. O cliente é uma aplicação de terminal que consome essas operações remotamente.

**Autor:** Murilo Caetano de Melo Pereira

## Sumário

- [Tecnologias](#tecnologias)
- [Arquitetura](#arquitetura)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Requisitos](#requisitos)
- [Como executar](#como-executar)
- [Configuração](#configuração)
- [API](#api)
- [Tratamento de erros](#tratamento-de-erros)
- [Exemplo de uso](#exemplo-de-uso)
- [Decisões de projeto](#decisões-de-projeto)
- [Limitações conhecidas](#limitações-conhecidas)
- [Licença](#licença)

## Tecnologias

| Tecnologia | Uso |
|---|---|
| Python 3.14 | Linguagem de implementação |
| SQLite (`sqlite3`) | Banco de dados e persistência |
| XML-RPC (`xmlrpc`) | Protocolo de RPC, com XML transportado via HTTP |

Nenhuma dependência externa é necessária: tudo vem da biblioteca padrão do Python.

## Arquitetura

O sistema segue uma **arquitetura em camadas**, com baixo acoplamento e responsabilidades bem definidas.

```mermaid
flowchart TD
    C[Cliente] -- "XML-RPC / HTTP" --> S[Servidor]
    S --> A[AdaptadorRPC]
    A --> E[EstoqueService]
    E --> R[EstoqueRepositorio]
    R --> D[(SQLite)]
```

| Camada | Arquivo | Responsabilidade |
|---|---|---|
| Cliente | `Cliente.py` | Interface de usuário (menu no terminal) |
| Servidor | `Servidor.py` | Servidor XML-RPC multithread |
| AdaptadorRPC | `AdaptadorRPC.py` | Converte exceções de domínio em `Fault` do XML-RPC |
| EstoqueService | `EstoqueService.py` | Regras de negócio e lógica de execução |
| EstoqueRepositorio | `EstoqueRepositorio.py` | Acesso ao banco de dados |

## Estrutura do projeto

```
.
├── AdaptadorRPC.py        # Tradução de exceções para Faults e despacho de métodos
├── Cliente.py             # Cliente de terminal
├── Exceptions.py          # Exceções de domínio
├── EstoqueRepositorio.py  # Persistência (SQLite)
├── EstoqueService.py      # Regras de negócio
├── Servidor.py            # Servidor XML-RPC multithread
├── LICENSE                # Licença MIT
└── README.md
```

O arquivo de banco `app.db` é criado automaticamente no diretório de execução do servidor.

## Requisitos

- Python 3.10 ou superior (o cliente usa `match`). O projeto foi desenvolvido com Python 3.14.
- Nenhum pacote adicional.

## Como executar

1. Inicie o servidor:

   ```bash
   python Servidor.py
   ```

   Ao subir, o servidor imprime o endereço em que está escutando. Por padrão, escuta na porta `8080` em todas as interfaces de rede:

   ```text
   Server OK. Escutando em 0.0.0.0:8080
   ```

   Host e porta podem ser alterados por variáveis de ambiente (veja [Configuração](#configuração)).

2. Em outro terminal, inicie o cliente:

   ```bash
   python Cliente.py
   ```

Por padrão, o cliente se conecta a `http://127.0.0.1:8080/RPC2`. Para usar um servidor em outra máquina, defina a variável de ambiente `ESTOQUE_URL` (veja [Configuração](#configuração)).

## Configuração

| Parâmetro | Arquivo | Valor padrão | Descrição |
|---|---|---|---|
| `ESTOQUE_HOST` | variável de ambiente (lida em `Servidor.py`) | `0.0.0.0` | Interfaces em que o servidor escuta (`0.0.0.0` = todas; `127.0.0.1` = somente a própria máquina) |
| `ESTOQUE_PORT` | variável de ambiente (lida em `Servidor.py`) | `8080` | Porta do servidor (deve ser um número inteiro) |
| `ESTOQUE_URL` | variável de ambiente (lida em `Cliente.py`) | `http://127.0.0.1:8080/RPC2` | Endereço do servidor usado pelo cliente |
| Banco de dados | `EstoqueRepositorio.py` | `app.db` | Arquivo SQLite, criado no diretório atual |

### Conectando a um servidor remoto

Defina `ESTOQUE_URL` antes de executar o cliente, substituindo o IP pelo da máquina onde o servidor está rodando:

**Linux / macOS**

```bash
ESTOQUE_URL=http://192.168.1.190:8080/RPC2 python Cliente.py
```

**Windows (cmd)**

```bat
set ESTOQUE_URL=http://192.168.1.190:8080/RPC2
python Cliente.py
```

**Windows (PowerShell)**

```powershell
$env:ESTOQUE_URL = "http://192.168.1.190:8080/RPC2"
python Cliente.py
```

No `cmd`, não use aspas nem deixe espaço depois da URL, pois eles passam a fazer parte do valor.

Como o servidor escuta em todas as interfaces por padrão, a máquina remota precisa conseguir alcançar a porta do servidor (`8080` por padrão; verifique o firewall).

### Usando outra porta ou restringindo o host

Defina `ESTOQUE_PORT` (e, opcionalmente, `ESTOQUE_HOST`) ao iniciar o servidor, e ajuste a `ESTOQUE_URL` do cliente para a mesma porta:

```bash
# Servidor (Linux / macOS)
ESTOQUE_PORT=9000 python Servidor.py

# Cliente (Linux / macOS)
ESTOQUE_URL=http://127.0.0.1:9000/RPC2 python Cliente.py
```

No Windows, defina as variáveis com `set` (`cmd`) ou `$env:` (PowerShell), como mostrado acima.

Para aceitar apenas conexões da própria máquina, use `ESTOQUE_HOST=127.0.0.1`. Com o valor padrão (`0.0.0.0`), qualquer máquina que alcance a porta pode enviar requisições, e o servidor não possui autenticação.

## API

Todos os métodos são expostos pelo servidor em `/RPC2`. Nomes de produto são normalizados (`strip().lower()`), então `"Pão"`, `"Pão "` e `"pão"` referem-se ao mesmo produto.

| Método | Parâmetros | Retorno | Erros possíveis |
|---|---|---|---|
| `cadastrar_produto` | `produto: str`, `quantidade: int = 0` | Quantidade inicial (`int`) | Nome vazio, quantidade negativa, produto já existente |
| `adicionar_item` | `produto: str`, `quantidade: int` (> 0) | Nova quantidade (`int`) | Produto inexistente, quantidade inválida |
| `remover_item` | `produto: str`, `quantidade: int` (> 0) | Nova quantidade (`int`) | Estoque insuficiente, produto inexistente, quantidade inválida |
| `consultar_estoque` | `produto: str` | Quantidade em estoque (`int`) | Produto inexistente |
| `listar_estoque` | nenhum | Lista de `(produto, quantidade)` | nenhum |
| `historico_movimentacoes` | `produto: str` | Lista de `(data, tipo, quantidade)` | Produto inexistente |

Detalhes:

- `tipo` em `historico_movimentacoes` é `"ENTRADA"` ou `"SAIDA"`.
- Um cadastro com quantidade inicial maior que zero registra uma movimentação de `ENTRADA`.
- O servidor também registra as funções de introspecção do XML-RPC (`system.listMethods`, etc.).
- Tuplas são serializadas como listas pelo XML-RPC.

### Chamando a API diretamente

Qualquer cliente XML-RPC pode ser usado. Exemplo em Python:

```python
import xmlrpc.client

proxy = xmlrpc.client.ServerProxy("http://127.0.0.1:8080/RPC2", allow_none=True)

proxy.cadastrar_produto("Abóbora", 100)
print(proxy.adicionar_item("abóbora", 20))     # 120
print(proxy.remover_item("abóbora", 5))        # 115
print(proxy.listar_estoque())                  # [['abóbora', 115]]

try:
    proxy.remover_item("abóbora", 1000)
except xmlrpc.client.Fault as f:
    print(f.faultCode, f.faultString)          # 3 Estoque insuficiente. Estoque disponivel:115
```

## Tratamento de erros

O `AdaptadorRPC` intercepta as exceções de domínio e as converte em `xmlrpc.client.Fault` com um código próprio e uma mensagem limpa.

| Código | Erro |
|---|---|
| 1 | Erro genérico |
| 2 | Produto inexistente |
| 3 | Estoque insuficiente |
| 4 | Quantidade inválida |
| 5 | Produto já existente |
| 6 | Nome inválido |
| 99 | Método inexistente |

Métodos iniciados por `_` nunca são acessíveis remotamente, o que protege atributos internos como o repositório e o lock.

## Exemplo de uso

Sessão real do cliente de terminal (o menu é exibido a cada operação e foi omitido por brevidade):

```text
=== Controle de Estoque ===
1 - Cadastrar produto
2 - Adicionar item
3 - Remover item
4 - Consultar estoque
5 - Listar estoque
6 - Histórico de movimentações
0 - Sair

Escolha:1
Nome do produto:Abóbora
Quantidade:100
Sucesso. Quantidade em estoque: 100

Escolha:1
Nome do produto:Pão
Quantidade:3
Sucesso. Quantidade em estoque: 3

Escolha:2
Nome do produto:abóbora
Quantidade:20
Sucesso. Novo valor no estoque: 120

Escolha:3
Nome do produto:pão
Quantidade:10
Erro: Estoque insuficiente. Estoque disponivel:3

Escolha:3
Nome do produto:Pão
Quantidade:1
Sucesso. Novo valor no estoque: 2

Escolha:4
Nome do produto:Abóbora
Sucesso. Valor no estoque: 120

Escolha:5
Lista de produtos em estoque:
abóbora: 120
pão: 2

Escolha:6
Nome do produto:Abóbora
Historico de transações de Abóbora:
2026-11-10 19:36:20.176890: ENTRADA, quantidade: 100
2026-11-10 19:37:02.101507: ENTRADA, quantidade: 20

Escolha:6
Nome do produto:Pão
Historico de transações de Pão:
2026-11-10 19:36:34.784182: ENTRADA, quantidade: 3
2026-11-10 19:37:23.366354: SAIDA, quantidade: 1
```

## Decisões de projeto

**Python.** A biblioteca padrão já oferece RPC e banco de dados, dispensando dependências externas, e a sintaxe enxuta permite operações mais complexas com menos código.

**Arquitetura em camadas.** Estrutura simples, baixo acoplamento e responsabilidades bem definidas.

**Servidor**
- **XML-RPC:** faz parte da biblioteca padrão, não exige instalação e é condizente com a escala do projeto.
- **`socketserver.ThreadingMixIn`:** combinado com `SimpleXMLRPCServer` por herança múltipla, permite atender clientes de forma concorrente.

**AdaptadorRPC**
- **`_dispatch`:** intercepta as chamadas e traduz exceções do sistema em `Fault`s, com código próprio e mensagem limpa.

**EstoqueService**
- **`threading.RLock`:** impede que várias threads alterem o repositório ao mesmo tempo, evitando condições de corrida e o compartilhamento de um mesmo cursor SQL entre threads. Por ser reentrante, permite que a mesma thread readquira o lock sem bloquear.
- **`cadastrar_produto`:** como `adicionar_item` falha quando o produto não existe, é necessário um método dedicado para criar produtos novos.
- **`strip().lower()`:** normaliza os nomes, evitando duplicatas como `"Pão"`, `"Pão "` e `"pão"`.

**EstoqueRepositorio**
- **`sqlite3`:** biblioteca padrão, sem instalação, com persistência. A lista de produtos e o histórico se representam naturalmente como tabelas.
- **`transacao`:** gerenciador de contexto que deixa a camada de serviço responsável pelos commits. Em caso de exceção, é feito rollback.
- **`check_same_thread=False`:** necessário porque cada requisição é atendida em uma thread diferente. O uso concorrente é seguro porque todo acesso ao repositório é serializado pelo `RLock` do `EstoqueService`.

## Limitações conhecidas

- A comunicação usa **HTTP sem criptografia** e não há autenticação. Adequado para fins didáticos e redes controladas, não para produção.
- O serviço compartilha uma única conexão SQLite protegida por um lock global, o que limita a escalabilidade.

## Licença

Distribuído sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.
