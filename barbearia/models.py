from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User


class Cliente(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil_cliente')
    nome = models.CharField(max_length=100)
    telefone = models.CharField(max_length=20)
    email = models.EmailField(unique=True)

    def __str__(self):
        return self.nome


class Barbeiro(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil_barbeiro')
    nome = models.CharField(max_length=100)
    ativo = models.BooleanField(default=True)
    especialidade_principal = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Ex: Corte Tesoura, Barba, Degradê"
    )

    def __str__(self):
        return self.nome


class Servico(models.Model):
    nome = models.CharField(max_length=100)
    descricao = models.TextField(blank=True, null=True)
    valor_padrao = models.DecimalField(max_digits=10, decimal_places=2)
    duracao_minutos = models.PositiveIntegerField(help_text="Duração média em minutos")

    def __str__(self):
        return f"{self.nome} - R$ {self.valor_padrao}"


class Disponibilidade(models.Model):
    class DiaSemana(models.IntegerChoices):
        DOMINGO = 1, 'Domingo'
        SEGUNDA = 2, 'Segunda-feira'
        TERCA = 3, 'Terça-feira'
        QUARTA = 4, 'Quarta-feira'
        QUINTA = 5, 'Quinta-feira'
        SEXTA = 6, 'Sexta-feira'
        SABADO = 7, 'Sábado'

    barbeiro = models.ForeignKey(
        Barbeiro,
        on_delete=models.CASCADE,
        related_name='disponibilidades'
    )
    dia_semana = models.IntegerField(choices=DiaSemana.choices)
    hora_inicio = models.TimeField()
    hora_fim = models.TimeField()

    class Meta:
        verbose_name_plural = "Disponibilidades"

    def __str__(self):
        return f"{self.barbeiro.nome} - {self.get_dia_semana_display()} ({self.hora_inicio} às {self.hora_fim})"



class Agendamento(models.Model):
    STATUS_CHOICES = [
        ('Agendado', 'Agendado'),
        ('Concluido', 'Concluído'),
        ('Cancelado', 'Cancelado'),
    ]

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name='agendamentos'
    )
    barbeiro = models.ForeignKey(
        Barbeiro,
        on_delete=models.PROTECT,
        related_name='agendamentos'
    )
    servico = models.ForeignKey(
        Servico,
        on_delete=models.PROTECT,
        related_name='agendamentos'
    )
    data_hora = models.DateTimeField()
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Agendado'
    )

    def __str__(self):
        return f"{self.cliente.nome} com {self.barbeiro.nome} em {self.data_hora.strftime('%d/%m/%Y %H:%M')}"


class Historico(models.Model):
    agendamento = models.OneToOneField(
        Agendamento,
        on_delete=models.CASCADE,
        related_name='historico'
    )
    data_conclusao = models.DateTimeField(auto_now_add=True)
    observacoes = models.TextField(blank=True, null=True)
    avaliacao = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        blank=True,
        null=True,
        help_text="Nota de 1 a 5"
    )

    class Meta:
        verbose_name_plural = "Históricos"

    def __str__(self):
        return f"Histórico - {self.agendamento}"
