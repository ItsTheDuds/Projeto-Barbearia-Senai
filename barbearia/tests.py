from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Agendamento, Barbeiro, Cliente, Horario, Servico


class AgendaTests(TestCase):
    """Verifica os modelos e os fluxos de cliente e barbeiro."""

    @classmethod
    def setUpTestData(cls):
        usuario = User.objects.create_user(username='cliente')
        cls.cliente = Cliente.objects.create(
            usuario=usuario, nome='Ana', email='ana@example.com',
        )
        usuario = User.objects.create_user(username='barbeiro')
        cls.barbeiro = Barbeiro.objects.create(usuario=usuario, nome='Carlos')
        cls.servico = Servico.objects.create(
            nome='Corte', valor_padrao=Decimal('30.00'), duracao_minutos=30,
        )
        data_hora = timezone.now() + timedelta(days=1)
        cls.horario = Horario.objects.create(
            barbeiro=cls.barbeiro, data_hora=data_hora,
        )
        cls.outro_horario = Horario.objects.create(
            barbeiro=cls.barbeiro, data_hora=data_hora + timedelta(hours=1),
        )

    def test_relacionamentos_e_rotulos(self):
        self.assertEqual(str(self.cliente), 'Ana')
        self.assertEqual(str(self.servico), 'Corte - R$ 30.00')
        self.assertEqual(self.barbeiro.horarios.first(), self.horario)

    def test_cadastro_cria_usuario_e_perfil(self):
        cadastro = reverse('cadastro_cliente')
        self.assertContains(self.client.get(cadastro), 'Cadastro de Cliente')
        resposta = self.client.post(cadastro, {
            'usuario': 'Maria',
            'nome': 'Maria',
            'telefone': '62999999999',
            'email': 'maria@example.com',
            'senha': 'senha-maria',
        })
        self.assertRedirects(resposta, reverse('painel'))
        perfil = Cliente.objects.get(email='maria@example.com')
        self.assertEqual(perfil.usuario.username, 'maria')
        self.assertTrue(perfil.usuario.check_password('senha-maria'))

    def test_barbeiro_cadastra_edita_e_exclui_horario(self):
        self.client.force_login(self.barbeiro.usuario)
        novo_horario = reverse('novo_horario')
        data_hora = timezone.localtime(self.horario.data_hora) + timedelta(days=1)
        formato = '%Y-%m-%dT%H:%M'
        self.assertContains(self.client.get(novo_horario), 'Salvar Horário')
        resposta = self.client.post(
            novo_horario, {'data_hora': data_hora.strftime(formato)},
        )
        self.assertRedirects(resposta, reverse('painel'))

        horario = self.barbeiro.horarios.last()
        self.assertTrue(horario.disponivel)
        edicao = reverse('editar_horario', args=[horario.pk])
        data_editada = (data_hora + timedelta(hours=1)).strftime(formato)
        resposta = self.client.post(edicao, {'data_hora': data_editada})
        self.assertRedirects(resposta, reverse('painel'))
        horario.refresh_from_db()
        self.assertEqual(
            timezone.localtime(horario.data_hora).strftime(formato), data_editada,
        )

        exclusao = reverse('excluir_horario', args=[horario.pk])
        self.assertRedirects(self.client.post(exclusao), reverse('painel'))
        self.assertFalse(Horario.objects.filter(pk=horario.pk).exists())

    def test_cliente_agenda_remarca_e_cancela(self):
        self.client.force_login(self.cliente.usuario)
        resposta = self.client.post(reverse('novo_agendamento'), {
            'horario': self.horario.pk,
            'servico': self.servico.pk,
        })
        self.assertRedirects(resposta, reverse('painel'))
        agendamento = Agendamento.objects.get()
        self.assertEqual(agendamento.valor, self.servico.valor_padrao)
        self.horario.refresh_from_db()
        self.assertFalse(self.horario.disponivel)

        resposta = self.client.post(
            reverse('editar_agendamento', args=[agendamento.pk]),
            {'horario': self.outro_horario.pk, 'servico': self.servico.pk},
        )
        self.assertRedirects(resposta, reverse('painel'))
        self.horario.refresh_from_db()
        self.outro_horario.refresh_from_db()
        self.assertTrue(self.horario.disponivel)
        self.assertFalse(self.outro_horario.disponivel)

        cancelamento = reverse('cancelar_agendamento', args=[agendamento.pk])
        self.assertRedirects(self.client.get(cancelamento), reverse('painel'))
        agendamento.refresh_from_db()
        self.assertEqual(agendamento.status, Agendamento.AGENDADO)

        self.assertRedirects(self.client.post(cancelamento), reverse('painel'))
        agendamento.refresh_from_db()
        self.outro_horario.refresh_from_db()
        self.assertEqual(agendamento.status, Agendamento.CANCELADO)
        self.assertTrue(self.outro_horario.disponivel)

    def test_barbeiro_conclui_atendimento(self):
        self.client.force_login(self.cliente.usuario)
        self.client.post(reverse('novo_agendamento'), {
            'horario': self.horario.pk,
            'servico': self.servico.pk,
        })
        agendamento = Agendamento.objects.get()

        self.client.force_login(self.barbeiro.usuario)
        resposta = self.client.post(
            reverse('concluir_agendamento', args=[agendamento.pk]),
            {'observacoes': '  Corte finalizado  '},
        )
        self.assertRedirects(resposta, reverse('painel'))

        agendamento.refresh_from_db()
        self.assertEqual(agendamento.status, Agendamento.CONCLUIDO)
        self.assertEqual(agendamento.observacoes, 'Corte finalizado')
        self.assertIsNotNone(agendamento.data_conclusao)

        painel = self.client.get(reverse('painel'), {'status': 'Concluido'})
        self.assertContains(painel, 'Corte finalizado')
        self.assertContains(painel, '?status=Concluido')
