from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


def formatar_data_hora(data_hora):
    """Formata um datetime respeitando o fuso horário configurado no Django."""
    if timezone.is_aware(data_hora):
        data_hora = timezone.localtime(data_hora)
    return data_hora.strftime('%d/%m/%Y %H:%M')


class Cliente(models.Model):
    """Representa o perfil de um cliente vinculado a um usuário do Django."""

    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='perfil_cliente',
    )
    nome = models.CharField(max_length=100)
    telefone = models.CharField(max_length=20)
    email = models.EmailField(unique=True)

    def __str__(self):
        return self.nome


class Barbeiro(models.Model):
    """Representa um barbeiro cadastrado para realizar atendimentos."""

    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='perfil_barbeiro',
    )
    nome = models.CharField(max_length=100)
    ativo = models.BooleanField(default=True)
    especialidade_principal = models.CharField(
        max_length=100,
        blank=True,
        default='',
        help_text='Ex: Corte Tesoura, Barba, Degradê',
    )

    def __str__(self):
        return self.nome


class Servico(models.Model):
    """Representa um serviço oferecido pela barbearia com preço e duração."""

    nome = models.CharField(max_length=100)
    descricao = models.TextField(blank=True, default='')
    valor_padrao = models.DecimalField(max_digits=10, decimal_places=2)
    duracao_minutos = models.PositiveIntegerField(
        help_text='Duração média em minutos',
    )

    def __str__(self):
        return f'{self.nome} - R$ {self.valor_padrao}'


class Horario(models.Model):
    """Representa um horário disponibilizado por um barbeiro na agenda."""

    barbeiro = models.ForeignKey(
        Barbeiro,
        on_delete=models.CASCADE,
        related_name='horarios',
    )
    data_hora = models.DateTimeField()
    disponivel = models.BooleanField(default=True)

    class Meta:
        ordering = ['data_hora']
        constraints = [
            models.UniqueConstraint(
                fields=['barbeiro', 'data_hora'],
                name='horario_unico_por_barbeiro',
            ),
        ]

    def __str__(self):
        return f'{self.barbeiro.nome} - {formatar_data_hora(self.data_hora)}'


class Agendamento(models.Model):
    """Registra o agendamento de um cliente em um horário disponível."""

    AGENDADO = 'Agendado'
    CONCLUIDO = 'Concluido'
    CANCELADO = 'Cancelado'

    STATUS_CHOICES = [
        (AGENDADO, 'Agendado'),
        (CONCLUIDO, 'Concluído'),
        (CANCELADO, 'Cancelado'),
    ]

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name='agendamentos',
    )
    # Protege o histórico quando um horário ou serviço é excluído.
    horario = models.ForeignKey(
        Horario,
        on_delete=models.PROTECT,
        related_name='agendamentos',
    )
    servico = models.ForeignKey(
        Servico,
        on_delete=models.PROTECT,
        related_name='agendamentos',
    )
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=AGENDADO,
    )
    observacoes = models.TextField(blank=True, default='')
    data_conclusao = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f'{self.cliente.nome} - {self.horario}'
