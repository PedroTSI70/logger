# FlaskApp-2025 - Sistema de Censo Escolar

API Flask para gerenciamento de dados do Censo Escolar (Educação Básica).

## 🚀 Funcionalidades

- CRUD de usuários (JSON)
- CRUD de instituições de ensino (JSON)
- Consulta paginada de dados do PostgreSQL
- Ranking de instituições por ano (2022, 2023, 2024)
- Endpoints para usuários e instituições do banco PostgreSQL

## 📋 Pré-requisitos

- Python 3.8+
- pip
- Docker

## 🔧 Instalação

1. Clone o repositório:
```bash
git clone <seu-repositorio>
cd FlaskApp-2025
```

2. Crie e ative o ambiente virtual:
```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/Mac:
source .venv/bin/activate
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

## 🐘 Configurar PostgreSQL via Docker

Execute o comando abaixo para criar e iniciar o container PostgreSQL:

```bash
docker run --name postgres-flask -e POSTGRES_PASSWORD=admin123 -e POSTGRES_USER=admin -e POSTGRES_DB=flaskapp_db -p 5432:5432 -d postgres:15
```

| Campo | Valor |
|-------|-------|
| Host | `localhost` |
| Porta | `5432` |
| Banco | `flaskapp_db` |
| Usuário | `admin` |
| Senha | `admin123` |

### Comandos úteis Docker

```bash
# Verificar se o container está rodando
docker ps

# Iniciar container (se parado)
docker start postgres-flask

# Parar container
docker stop postgres-flask

# Remover container
docker rm postgres-flask
```

## 📊 Configuração dos Dados

### Criar tabelas Postgres e carregar dados do CSV

```bash
python initpostdb.py
```

Este comando irá:
- Criar as tabelas `tb_usuario`, `tb_instituicao` e `tb_instituicao_ranking`
- Inserir usuário padrão
- Carregar dados dos CSVs (2022, 2023, 2024)

### Tabelas criadas

| Tabela | Descrição |
|--------|-----------|
| `tb_usuario` | Usuários do sistema |
| `tb_instituicao` | Instituições de ensino (2024) |
| `tb_instituicao_ranking` | Ranking por ano (2022, 2023, 2024) |

## ▶️ Executando a aplicação

```bash
python app.py
```

A API estará disponível em: `http://localhost:5000`

Ou use o Flask CLI:
```bash
flask run --debug
```

## 📡 Endpoints

### Geral
- `GET /` - Retorna versão da API

### Usuários (JSON)
- `GET /usuarios` - Lista todos os usuários
- `GET /usuarios/<id>` - Busca usuário por ID
- `POST /usuarios` - Cria novo usuário
- `PUT /usuarios/<id>` - Atualiza usuário
- `DELETE /usuarios/<id>` - Remove usuário

### Instituições de Ensino (JSON)
- `GET /instituicoesensino` - Lista todas as instituições
- `GET /instituicoesensino/<codigo>` - Busca instituição por código
- `POST /instituicoesensino` - Cria nova instituição
- `PUT /instituicoesensino/<codigo>` - Atualiza instituição
- `DELETE /instituicoesensino/<codigo>` - Remove instituição

### PostgreSQL - Usuários
- `GET /postgres/usuarios` - Lista todos os usuários do banco
- `GET /postgres/usuarios/<id>` - Busca usuário por ID no banco

### PostgreSQL - Instituições
- `GET /postgres/instituicoes` - Lista instituições com paginação
  - Parâmetros opcionais:
    - `page` (padrão: 1) - Número da página
    - `per_page` (padrão: 100, máximo: 500) - Registros por página
  - Exemplo: `/postgres/instituicoes?page=2&per_page=50`
- `GET /postgres/instituicoes/<id>` - Busca instituição por ID no banco

### PostgreSQL - Ranking
- `GET /postgres/ranking/<ano>` - Retorna top 10 instituições do ano
  - Anos disponíveis: 2022, 2023, 2024
  - Exemplo: `/postgres/ranking/2024`

## 📝 Exemplos de uso

### Paginação de Instituições
```bash
# Primeira página (100 registros)
GET http://localhost:5000/postgres/instituicoes

# Segunda página com 50 registros
GET http://localhost:5000/postgres/instituicoes?page=2&per_page=50

# Resposta inclui metadados de paginação
{
  "instituicoes": [...],
  "page": 2,
  "per_page": 50,
  "total": 215545,
  "total_pages": 4311
}
```

### Ranking por Ano
```bash
# Top 10 instituições de 2024
GET http://localhost:5000/postgres/ranking/2024

# Resposta
[
  {
    "nu_ranking": 1,
    "no_entidade": "INSTITUTO MONITOR LTDA",
    "co_entidade": "35257916",
    "sg_uf": "SP",
    "qt_mat_total": 40174,
    ...
  },
  ...
]
```

## 🗂️ Estrutura do Projeto

```
FlaskApp-2025/
├── app.py                          # Aplicação Flask principal
├── initpostdb.py                   # Script de inicialização PostgreSQL
├── schema.sql                      # Esquema do banco de dados
├── requirements.txt                # Dependências Python
├── microdados_ed_basica_2022.csv   # Dados do Censo 2022
├── microdados_ed_basica_2023.csv   # Dados do Censo 2023
├── microdados_ed_basica_2024.csv   # Dados do Censo 2024
├── models/                         # Modelos de dados
│   ├── Usuario.py
│   └── InstituicaoEnsino.py
├── helpers/                        # Funções auxiliares
│   ├── application/
│   │   └── __init__.py
│   ├── database/
│   │   └── __init__.py
│   └── data/
│       └── __init__.py
└── data/                           # Arquivos JSON
    ├── usuarios.json
    └── instituicoesensino.json
```

## 🛠️ Tecnologias

- Flask
- PostgreSQL 15
- Docker
- psycopg2
- pandas

## 📄 Observações

- Os arquivos CSV originais não estão incluídos no repositório devido ao tamanho
- O container Docker deve estar rodando para a aplicação funcionar
- A paginação é recomendada para consultas com grandes volumes de dados

## 👨‍💻 Autor

Desenvolvido como projeto acadêmico para a disciplina de Programação Web 2.