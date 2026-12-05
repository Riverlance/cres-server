# cres-server

* O procedimento abaixo considera que você esteja na pasta raiz do projeto (onde se encontra o README.md).



## Inicialização

Atualize o sistema:
```bash
sudo apt update
```

Instale o Python 3.14, caso ainda não esteja instalado:
```bash
sudo apt install -y python3.14 python3.14-venv
```



## Ambiente virtual

Crie um ambiente virtual:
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

Ative o ambiente virtual:
```bash
source venv/bin/activate
```



## Dependências

Certifique-se de instalar as dependências:
```bash
pip install -r requirements.txt
```
