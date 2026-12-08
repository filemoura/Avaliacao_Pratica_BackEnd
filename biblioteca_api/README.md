# API REST - Biblioteca

API desenvolvida em Python, Flask e SQLite para gerenciar autores, livros e usuários, com autenticação JWT e controle de acesso por perfil.

## 1. Instalação

```bash
python -m venv venv
```

Windows:
```bash
venv\Scripts\activate
```

Linux/macOS:
```bash
source venv/bin/activate
```

Instale as dependências:
```bash
pip install -r requirements.txt
```

## 2. Executar

Defina uma chave JWT própria antes de iniciar (PowerShell):
```powershell
$env:JWT_SECRET_KEY="coloque-uma-chave-forte"
```

Inicie a API:
```bash
python app.py
```

A API ficará disponível em `http://127.0.0.1:5000`. O banco `biblioteca.db` e as tabelas são criados automaticamente.

## 3. Criar administrador

Em outro terminal, com o ambiente virtual ativado:
```bash
flask --app app criar-admin
```
Informe nome, e-mail e senha. O cadastro público em `/cadastro` sempre cria perfil `usuario`, impedindo que qualquer pessoa se torne administradora enviando um campo no JSON.

## 4. Autenticação

### Cadastro
`POST /cadastro`
```json
{"nome":"Miguel Moura","email":"miguel@email.com","senha":"123456"}
```

### Login
`POST /login`
```json
{"email":"miguel@email.com","senha":"123456"}
```

Copie o token retornado. Nas rotas protegidas, envie o cabeçalho:
`Authorization: Bearer SEU_TOKEN`

### Perfil
`GET /perfil`

## 5. Rotas

| Método | Endpoint | Acesso |
|---|---|---|
| GET | `/autores` | Autenticado |
| GET | `/autores/<id>` | Autenticado |
| POST | `/autores` | Administrador |
| PUT | `/autores/<id>` | Administrador |
| DELETE | `/autores/<id>` | Administrador |
| GET | `/livros` | Autenticado |
| GET | `/livros/<id>` | Autenticado |
| POST | `/livros` | Administrador |
| PUT | `/livros/<id>` | Administrador |
| DELETE | `/livros/<id>` | Administrador |
| POST | `/cadastro` | Público |
| POST | `/login` | Público |
| GET | `/perfil` | Autenticado |

## 6. Exemplos de dados

Criar autor (`POST /autores`):
```json
{"nome":"Machado de Assis","nacionalidade":"Brasileira"}
```

Criar livro (`POST /livros`):
```json
{"titulo":"Dom Casmurro","ano":1899,"autor_id":1}
```

Atualizar autor (`PUT /autores/1`):
```json
{"nome":"Machado de Assis","nacionalidade":"Brasileira"}
```

Atualizar livro (`PUT /livros/1`):
```json
{"titulo":"Dom Casmurro","ano":1899,"autor_id":1}
```

## 7. Testes no Postman ou Thunder Client

1. Crie um administrador pelo comando `flask --app app criar-admin`.
2. Faça login em `/login` com o administrador e copie o JWT.
3. Envie o token como Bearer Token para cadastrar, consultar, atualizar e excluir autores e livros.
4. Cadastre um usuário comum em `/cadastro` e faça login com ele.
5. Com o token comum, acesse `/perfil` (sucesso) e tente `POST /livros` (deve retornar 403).
6. Acesse `/perfil` sem token (deve retornar 401).
7. Consulte um ID inexistente (deve retornar 404).
8. Teste também campos obrigatórios ausentes e e-mail duplicado.

Códigos utilizados: `200` sucesso, `201` criado, `400` requisição inválida, `401` não autenticado, `403` sem permissão, `404` não encontrado e `409` conflito.
