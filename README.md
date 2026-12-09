# Sistema de Agendamento — Barbearia SENAI

Aplicação web desenvolvida em **Python**, **Django** e **Bootstrap 5** para a Avaliação Somativa N3 do curso Técnico em Desenvolvimento de Sistemas (SENAI Aparecida de Goiânia).

O sistema gerencia a agenda de uma barbearia com fluxos separados para **Barbeiros** e **Clientes**: o barbeiro disponibiliza e controla seus próprios horários livres, enquanto o cliente agenda, remarca ou cancela atendimentos apenas nos horários abertos.

## Funcionalidades

### Barbeiro
- Cadastro, listagem, edição e exclusão de horários disponíveis (**CRUD completo** de `Horario`).
- Bloqueio automático contra edição ou exclusão de horários já reservados ou com histórico de uso.
- Visualização dos atendimentos agendados com filtro por status (`Agendado`, `Concluído` e `Cancelado`).
- Conclusão de atendimentos com registro de observações e data/hora de finalização.

### Cliente
- Cadastro de conta e autenticação via usuário e senha.
- Criação de agendamentos escolhendo entre horários disponíveis e serviços cadastrados.
- Remarcação (troca de serviço ou mudança para outro horário livre, liberando o anterior).
- Cancelamento de agendamentos em aberto, preservando o histórico com status `Cancelado` e devolvendo o horário à agenda.
- Filtro de agendamentos por status no painel pessoal.

## Tecnologias Utilizadas

- **Python 3**
- **Django** (MVT, ORM, Autenticação, Forms, Messages e `TestCase`)
- **SQLite 3** (banco de dados local)
- **HTML5, CSS3 e Bootstrap 5** (layout responsivo com herança via `base.html`)

## Modelagem de Dados (DER)

```mermaid
erDiagram
    USER ||--o| CLIENTE : possui
    USER ||--o| BARBEIRO : possui
    BARBEIRO ||--o{ HORARIO : disponibiliza
    HORARIO ||--o{ AGENDAMENTO : recebe
    CLIENTE ||--o{ AGENDAMENTO : faz
    SERVICO ||--o{ AGENDAMENTO : compoe

    USER {
        int id PK
        varchar username UK
        varchar email
        varchar password
    }

    CLIENTE {
        int id PK
        int usuario_id FK
        varchar nome
        varchar telefone
        varchar email UK
    }

    BARBEIRO {
        int id PK
        int usuario_id FK
        varchar nome
        boolean ativo
        varchar especialidade_principal
    }

    SERVICO {
        int id PK
        varchar nome
        text descricao
        decimal valor_padrao
        int duracao_minutos
    }

    HORARIO {
        int id PK
        int barbeiro_id FK
        datetime data_hora
        boolean disponivel
    }

    AGENDAMENTO {
        int id PK
        int cliente_id FK
        int horario_id FK
        int servico_id FK
        decimal valor
        varchar status
        text observacoes
        datetime data_conclusao
    }
```

### Resumo dos Models e Relacionamentos

| Model | Descrição | Relacionamentos Principais |
| --- | --- | --- |
| `Cliente` | Perfil do cliente com dados de contato | `OneToOneField(User, on_delete=CASCADE)` |
| `Barbeiro` | Perfil do profissional e especialidade | `OneToOneField(User, on_delete=CASCADE)` |
| `Servico` | Serviços oferecidos com preço e duração | Referenciado por `Agendamento` |
| `Horario` | Horários abertos pelo barbeiro na agenda | `ForeignKey(Barbeiro, on_delete=CASCADE)` |
| `Agendamento` | Reserva entre cliente, horário e serviço | `ForeignKey(Cliente, CASCADE)`, `ForeignKey(Horario, PROTECT)`, `ForeignKey(Servico, PROTECT)` |

> O uso de `on_delete=PROTECT` em `Horario` e `Servico` impede a exclusão acidental de registros que já possuem agendamentos vinculados, garantindo integridade histórica.

## Como Executar o Projeto Localmente

### 1. Clonar o repositório
```bash
git clone [https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git](https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git)
cd SEU-REPOSITORIO
```

### 2. Criar e ativar o ambiente virtual
**Windows (PowerShell):**
```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar as dependências
```bash
pip install django
```
*(Ou `pip install -r requirements.txt`, caso tenha gerado o arquivo de dependências.)*

### 4. Aplicar as migrações e criar o superusuário
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Iniciar o servidor local
```bash
python manage.py runserver
```

Acesse `http://127.0.0.1:8000/` no navegador.

### Configuração Inicial Recomendada
1. Acesse `/admin/` com o superusuário criado.
2. Cadastre pelo menos um **Serviço** (ex.: Corte Masculino — R$ 40,00).
3. Cadastre pelo menos um **Barbeiro**, criando o usuário de login dele no botão `+` ao lado do campo `usuario`.
4. Faça login como barbeiro para abrir horários na agenda e teste o agendamento em `/cadastro/` como cliente.

## Como Executar os Testes Automatizados

```bash
python manage.py test
```

## Autoria

Desenvolvido por **Kalita** — Técnico em Desenvolvimento de Sistemas (SENAI Aparecida de Goiânia).
