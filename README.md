# cres-server

* O procedimento abaixo considera que você esteja na pasta raiz do projeto (onde se encontra o README.md).



## Inicialização

### .env

Duplique o arquivo `.default.dev.env` (desenvolvimento local) ou `.default.prod.env` (produção), e renomeie-o para `.env`. Esse arquivo possui as configurações do projeto com padrões dedicados para cada caso.

>[!caution]
  Certifique-se de preencher toda a configuração, principalmente as opções do banco de dados, antes de prosseguir. Ao iniciar a API, o banco de dados é criado caso não exista.

### Pacotes

Atualize a lista de pacotes:

```bash
sudo apt update
```

### Python

Instale o Python 3.14, caso ainda não esteja instalado:

```bash
sudo apt install -y python3.14 python3.14-venv
```

### PostgreSQL 19

Instale a ferramenta de configuração do repositório oficial:

```bash
sudo apt install -y postgresql-common
```

Configure o repositório APT do PostgreSQL. Se o comando apresentar uma confirmação (`algo como "Press Enter to continue, or Ctrl-C to abort."`), confirme para continuar:

```bash
sudo /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh
```

Atualize a lista de pacotes e instale o servidor PostgreSQL 19:

```bash
sudo apt update
sudo apt install -y postgresql-19
```

Inicie o serviço e confira se o cluster da versão 19 está ativo na porta 5432:

```bash
sudo service postgresql start
pg_lsclusters
```

Deve aparecer algo como:

```bash
Ver Cluster Port Status Owner    Data directory              Log file
19  main    5432 online postgres /var/lib/postgresql/19/main /var/log/postgresql/postgresql-19-main.log
```

Na saída de `pg_lsclusters`, procure a coluna da versão (`Ver`) `19`, confirme que o status (`Status`) é `online` e a porta (`Port`) é `5432`.

Por padrão, o projeto se conecta por TCP usando `DB_HOST=127.0.0.1` e as credenciais `postgres` / `postgres`. Vamos definir a senha do usuário `postgres` para corresponder a `DB_PASSWORD` que está no arquivo `.env` (duplicado a partir de `.default.dev.env` ou `.default.prod.env`). Ao executar o comando abaixo, aparecerá algo como `postgres=# `:

```bash
sudo -u postgres psql
```

Digite o seguinte comando (pode ser outra senha que desejar, mas lembre de atualizar em `DB_PASSWORD` do `.env` também):

```bash
postgres=# \password postgres
```

Informe a senha duas vezes e digite o comando para sair do terminal:

```bash
postgres=# \q
```

Depois, confirme a conexão TCP (precisará inserir a senha do usuário estabelecida):

```bash
psql -h 127.0.0.1 -p 5432 -U postgres -d postgres -W -c "SELECT version();"
```

O comando deve mostrar uma versão `PostgreSQL 19.0`. Algo como: `PostgreSQL 19.0 (Ubuntu 19.0-2.pgdg26.04+1) on x86_64-pc-linux-gnu, compiled by gcc (Ubuntu 15.2.0-16ubuntu1) 15.2.0, 64-bit`. Digite `q` para sair do terminal.



## Ambiente virtual

### Crie um ambiente virtual

```bash
python3.14 -m venv venv
```

Ou ative o ambiente virtual se já estiver criado:

```bash
source venv/bin/activate
```

Se precisar, desative o ambiente virtual:

```bash
deactivate
```

### Ative o ambiente virtual

```bash
source venv/bin/activate
```



## Dependências

Certifique-se de instalar as dependências:

```bash
pip install -r requirements.txt
```



## Execução

Inicie o FastAPI:

* Em desenvolvimento:

```bash
uvicorn main:app --env-file .env --reload
```

* Ou em produção:

```bash
uvicorn main:app --env-file .env
```
