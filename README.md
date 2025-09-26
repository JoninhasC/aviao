# Sistema de Cursos com Múltiplos Emails

Este sistema permite que usuários tenham múltiplos emails (pessoal e universitário) e recebam notificações em todos eles quando se inscrevem em cursos.

## Funcionalidades

- ✅ **Múltiplos emails por usuário**: Cada usuário pode ter vários emails
- ✅ **Tipos de email**: Pessoal e universitário
- ✅ **Email primário**: Um email pode ser definido como primário
- ✅ **Notificações**: Envio de notificações para todos os emails do usuário
- ✅ **Gerenciamento de cursos**: Inscrição e visualização de cursos
- ✅ **Interface web**: Interface intuitiva para gerenciar tudo

## Instalação

1. **Instalar dependências**:
```bash
pip install -r requirements.txt
```

2. **Executar o aplicativo**:
```bash
python app.py
```

3. **Criar dados de exemplo** (opcional):
```bash
python seed_data.py
```

## Como Usar

### 1. Cadastro
- Acesse `/register` para criar uma conta
- Informe pelo menos um email pessoal
- Opcionalmente, adicione um email universitário

### 2. Gerenciar Emails
- Acesse `/profile` para gerenciar seus emails
- Adicione novos emails (pessoal ou universitário)
- Defina qual email é primário
- Visualize o status de verificação

### 3. Cursos
- Acesse `/courses` para ver cursos disponíveis
- Inscreva-se nos cursos de interesse
- Receba notificações em todos os seus emails

## Estrutura do Banco de Dados

### Tabelas Principais

- **users**: Informações básicas do usuário
- **user_emails**: Emails associados a cada usuário
- **courses**: Cursos disponíveis
- **enrollments**: Inscrições de usuários em cursos
- **notifications**: Notificações enviadas

### Relacionamentos

- Um usuário pode ter múltiplos emails
- Um usuário pode se inscrever em múltiplos cursos
- Notificações são enviadas para todos os emails do usuário

## Exemplo de Uso

```python
# Criar usuário com múltiplos emails
user_service.create_user(
    username="maria.santos",
    password="senha123",
    first_name="Maria",
    last_name="Santos",
    personal_email="maria.pessoal@gmail.com",
    university_email="maria.santos@universidade.edu.br"
)

# Adicionar novo email
user_service.add_email_to_user(
    user_id=1,
    email="maria.trabalho@empresa.com",
    email_type="personal"
)

# Enviar notificação para todos os emails
user_service.send_notification_to_all_emails(
    user_id=1,
    course_id=1,
    subject="Novo conteúdo disponível",
    message="O novo módulo do curso está disponível!"
)
```

## Tecnologias Utilizadas

- **Backend**: Flask, SQLAlchemy
- **Frontend**: Bootstrap 5, HTML5, CSS3
- **Banco de Dados**: SQLite (configurável)
- **Autenticação**: Sistema próprio com hash de senhas

## Configuração

### Variáveis de Ambiente

- `DATABASE_URL`: URL do banco de dados (padrão: SQLite)
- `SECRET_KEY`: Chave secreta para sessões Flask

### Exemplo de Configuração

```bash
export DATABASE_URL="postgresql://user:password@localhost/courses"
export SECRET_KEY="sua-chave-secreta-aqui"
```

## API Endpoints

- `GET /`: Página inicial
- `GET/POST /register`: Cadastro de usuário
- `GET/POST /login`: Login
- `GET /logout`: Logout
- `GET /profile`: Perfil do usuário
- `POST /add_email`: Adicionar email
- `POST /set_primary_email`: Definir email primário
- `GET /courses`: Lista de cursos
- `GET /enroll/<course_id>`: Inscrever em curso
- `POST /send_notification/<course_id>`: Enviar notificação

## Dados de Exemplo

Após executar `python seed_data.py`, você terá:

- **Usuário**: `joao.silva` / Senha: `123456`
- **Emails**: 
  - `joao.pessoal@gmail.com` (pessoal, primário)
  - `joao.silva@universidade.edu.br` (universitário)
  - `joao.trabalho@empresa.com` (pessoal)
- **Cursos**: 4 cursos de exemplo criados
- **Inscrições**: Usuário inscrito em 2 cursos

## Desenvolvimento

Para contribuir com o projeto:

1. Clone o repositório
2. Instale as dependências
3. Execute os testes
4. Faça suas modificações
5. Teste as funcionalidades
6. Submeta um pull request

## Licença

Este projeto está sob a licença MIT. Veja o arquivo LICENSE para mais detalhes.