```mermaid
erDiagram
    CLIENTE ||--o{ AGENDAMENTO : faz
    BARBEIRO ||--o{ AGENDAMENTO : realiza
    BARBEIRO ||--o{ DISPONIBILIDADE : possui
    SERVICO ||--o{ AGENDAMENTO : compoe
    AGENDAMENTO ||--o| HISTORICO : gera

    CLIENTE {
        int id_cliente PK
        varchar nome
        varchar telefone
        varchar email
    }

    BARBEIRO {
        int id_barbeiro PK
        varchar nome
        boolean ativo
        varchar especialidade_principal
    }

    DISPONIBILIDADE {
        int id_disponibilidade PK
        int id_barbeiro FK
        int dia_semana
        time hora_inicio
        time hora_fim
    }

    SERVICO {
        int id_servico PK
        varchar nome
        decimal valor_padrao
        int duracao_minutos
    }

    AGENDAMENTO {
        int id_agendamento PK
        int id_cliente FK
        int id_barbeiro FK
        int id_servico FK
        datetime data_hora
        decimal valor
        varchar status
    }

    HISTORICO {
        int id_historico PK
        int id_agendamento FK
        datetime data_conclusao
        text observacoes
        int avaliacao
    }
```
