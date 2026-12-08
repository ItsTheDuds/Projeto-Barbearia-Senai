```erDiagram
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
