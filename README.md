# OnMarket - Marketplace com Flask

OnMarket é uma plataforma de vendas online para pequenas empresas desenvolvida em Python com Flask. O projeto permite que compradores encontrem e comprem produtos, pequenos vendedores gerenciem seu catálogo e pedidos, e administradores moderem usuários e operações da plataforma.

## Funcionalidades

### Compradores
- Cadastro, login e gerenciamento de perfil.
- Navegação por categorias e busca de produtos.
- Avaliação de produtos.
- Carrinho de compras e cálculo de frete.
- Finalização de pedidos com seleção de forma de pagamento.
- Histórico de compras e acompanhamento do pedido.
- Confirmação de recebimento.

### Vendedores
- Painel com métricas de vendas.
- Cadastro, edição e moderação dos próprios produtos.
- Upload de imagens em PNG, JPG, JPEG ou WEBP.
- Controle de estoque.
- Visualização e atualização de pedidos recebidos.

### Administradores
- Gestão de usuários e status das contas.
- Alteração de perfis de usuário.
- Moderação de produtos e categorias.
- Visualização e atualização do status dos pedidos.

### Segurança e conformidade
- Autenticação com Flask-Login e senhas armazenadas com hash.
- Proteção de formulários contra CSRF.
- Controle de acesso por perfil: comprador, vendedor e administrador.
- Registro de consentimento LGPD.
- Bloqueio de dados sensíveis de cartão nos registros de pagamento.
- Sessões configuradas com cookies HTTPOnly e SameSite.

## Tecnologias

- Python
- Flask
- Flask-SQLAlchemy e SQLAlchemy
- Flask-Migrate
- Flask-Login
- Flask-WTF
- MySQL ou SQLite para testes
- PyMySQL
- Jinja2
- HTML, CSS e JavaScript
- pytest
- Gunicorn

## Estrutura do projeto

```text
flask_marketplace/
|-- app/
|   |-- blueprints/       # Rotas por area da aplicacao
|   |-- services/         # Pagamentos, frete, busca e metricas
|   |-- static/           # CSS, JavaScript e uploads
|   |-- templates/        # Templates Jinja2
|   |-- decorators.py     # Validacao de perfis de acesso
|   |-- models.py         # Modelos e regras do banco
|   `-- __init__.py       # Fabricacao da aplicacao Flask
|-- migrations/           # Migracoes de banco, quando utilizadas
|-- scripts/              # Scripts auxiliares
|-- tests/                # Testes automatizados
|-- config.py             # Configuracoes de ambiente
|-- requirements.txt      # Dependencias Python
`-- run.py                # Inicializacao da aplicacao
```

## Pré-requisitos

- Python 3.10 ou superior
- MySQL Server
- Git

## Instalação e execução

### 1. Clonar o repositório

```powershell
git clone https://github.com/kauaadiaz/OnMarket.git
cd OnMarket
```

### 2. Criar o ambiente virtual

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configurar o banco MySQL

Crie o banco no MySQL:

```sql
CREATE DATABASE flask_marketplace
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

Crie um arquivo `.env` na raiz do projeto:

```env
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=troque-esta-chave-em-desenvolvimento
DATABASE_URL=mysql+pymysql://usuario:senha@localhost:3306/flask_marketplace?charset=utf8mb4
```

Substitua `usuario` e `senha` pelas credenciais do seu MySQL.

### 4. Iniciar a aplicação

```powershell
python run.py
```

A aplicação estará disponível em `http://localhost:5000`.

Na primeira execução, `run.py` cria as tabelas e as categorias padrão.

## Ambiente de testes

Os testes utilizam SQLite em memória e não exigem o MySQL:

```powershell
pytest -q
```

## API

A API pública fica disponível a partir de `/api/v1`:

| Método | Endpoint | Descrição |
|---|---|---|
| `GET` | `/api/v1/health` | Verifica o estado do serviço |
| `GET` | `/api/v1/categories` | Lista categorias |
| `GET` | `/api/v1/products` | Lista ou busca produtos |
| `GET` | `/api/v1/products/<id>` | Busca um produto pelo identificador |

A busca em `/api/v1/products` aceita os parâmetros `q` e `category_id`.

## Backup do banco

O projeto inclui o script `scripts/backup_mysql.sh` para gerar backups comprimidos do banco MySQL e remover arquivos anteriores a 15 dias.

No Git Bash ou em ambiente Linux, execute:

```bash
bash scripts/backup_mysql.sh
```

## Variáveis de ambiente

| Variável | Finalidade |
|---|---|
| `FLASK_APP` | Arquivo principal da aplicação |
| `FLASK_ENV` | Ambiente: development, testing ou production |
| `SECRET_KEY` | Chave usada para sessões e segurança |
| `DATABASE_URL` | URL de conexão com o banco |
| `TEST_DATABASE_URL` | Banco opcional usado pela configuração de testes |
