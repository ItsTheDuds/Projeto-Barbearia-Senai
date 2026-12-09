from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import AgendamentoForm, CadastroClienteForm, HorarioForm
from .models import Agendamento, Cliente, Horario


def cadastro_cliente(request):
    """Cadastra um novo usuário e cria seu perfil de cliente."""
    if request.method == 'POST':
        form = CadastroClienteForm(request.POST)
        if form.is_valid():
            dados = form.cleaned_data
            # O usuário e o perfil de cliente são gravados juntos.
            with transaction.atomic():
                usuario = User.objects.create_user(
                    username=dados['usuario'],
                    email=dados['email'],
                    password=dados['senha'],
                )
                Cliente.objects.create(
                    usuario=usuario,
                    nome=dados['nome'],
                    telefone=dados['telefone'],
                    email=dados['email'],
                )

            login(request, usuario)
            messages.success(request, 'Cadastro realizado com sucesso!')
            return redirect('painel')
    else:
        form = CadastroClienteForm()

    return render(request, 'barbearia/cadastro.html', {'form': form})


@login_required
def painel(request):
    """Exibe o painel do barbeiro ou do cliente com filtro por status."""
    usuario = request.user
    status_filtro = request.GET.get('status', '')
    opcoes_status = [
        ('', 'Todos'),
        (Agendamento.AGENDADO, 'Agendados'),
        (Agendamento.CONCLUIDO, 'Concluídos'),
        (Agendamento.CANCELADO, 'Cancelados'),
    ]
    status_validos = dict(Agendamento.STATUS_CHOICES)
    contexto_filtro = {
        'status_filtro': status_filtro,
        'opcoes_status': opcoes_status,
    }

    if hasattr(usuario, 'perfil_barbeiro'):
        barbeiro = usuario.perfil_barbeiro
        horarios = barbeiro.horarios.all()
        agendamentos = (
            Agendamento.objects.filter(horario__barbeiro=barbeiro)
            .select_related('cliente', 'servico', 'horario')
            .order_by('horario__data_hora')
        )
        if status_filtro in status_validos:
            agendamentos = agendamentos.filter(status=status_filtro)

        return render(
            request,
            'barbearia/painel_barbeiro.html',
            {
                'barbeiro': barbeiro,
                'horarios': horarios,
                'agendamentos': agendamentos,
                **contexto_filtro,
            },
        )

    if hasattr(usuario, 'perfil_cliente'):
        cliente = usuario.perfil_cliente
        agendamentos = (
            Agendamento.objects.filter(cliente=cliente)
            .select_related('horario__barbeiro', 'servico')
            .order_by('-horario__data_hora')
        )
        if status_filtro in status_validos:
            agendamentos = agendamentos.filter(status=status_filtro)

        return render(
            request,
            'barbearia/painel_cliente.html',
            {
                'cliente': cliente,
                'agendamentos': agendamentos,
                **contexto_filtro,
            },
        )

    if usuario.is_staff:
        return redirect('admin:index')

    messages.warning(request, 'Seu usuário ainda não possui perfil vinculado.')
    return redirect('login')


@login_required
def novo_horario(request):
    """Permite ao barbeiro cadastrar um novo horário disponível."""
    if not hasattr(request.user, 'perfil_barbeiro'):
        messages.error(request, 'Apenas barbeiros podem cadastrar horários.')
        return redirect('painel')

    barbeiro = request.user.perfil_barbeiro

    if request.method == 'POST':
        form = HorarioForm(request.POST, barbeiro=barbeiro)
        if form.is_valid():
            horario = form.save(commit=False)
            horario.barbeiro = barbeiro
            horario.save()
            messages.success(request, 'Horário adicionado à sua agenda!')
            return redirect('painel')
    else:
        form = HorarioForm(barbeiro=barbeiro)

    return render(
        request,
        'barbearia/horario_form.html',
        {
            'form': form,
            'titulo': 'Novo Horário Disponível',
            'texto_botao': 'Salvar Horário',
        },
    )


@login_required
def editar_horario(request, horario_id):
    """Permite ao barbeiro editar um horário próprio que ainda esteja livre."""
    if not hasattr(request.user, 'perfil_barbeiro'):
        messages.error(request, 'Apenas barbeiros podem editar horários.')
        return redirect('painel')

    barbeiro = request.user.perfil_barbeiro
    horario = get_object_or_404(Horario, id=horario_id, barbeiro=barbeiro)

    if not horario.disponivel:
        messages.error(request, 'Não é possível editar um horário já reservado.')
        return redirect('painel')

    if request.method == 'POST':
        form = HorarioForm(request.POST, instance=horario, barbeiro=barbeiro)
        if form.is_valid():
            form.save()
            messages.success(request, 'Horário atualizado com sucesso!')
            return redirect('painel')
    else:
        form = HorarioForm(instance=horario, barbeiro=barbeiro)

    return render(
        request,
        'barbearia/horario_form.html',
        {
            'form': form,
            'titulo': 'Editar Horário',
            'texto_botao': 'Salvar Alterações',
        },
    )


@login_required
def excluir_horario(request, horario_id):
    """Permite ao barbeiro excluir um horário livre sem histórico de uso."""
    if not hasattr(request.user, 'perfil_barbeiro'):
        messages.error(request, 'Apenas barbeiros podem excluir horários.')
        return redirect('painel')

    horario = get_object_or_404(
        Horario,
        id=horario_id,
        barbeiro=request.user.perfil_barbeiro,
    )

    if not horario.disponivel:
        messages.error(request, 'Não é possível excluir um horário já reservado.')
        return redirect('painel')

    if horario.agendamentos.exists():
        messages.error(
            request,
            'Este horário possui histórico de agendamentos e não pode ser excluído.',
        )
        return redirect('painel')

    if request.method == 'POST':
        horario.delete()
        messages.success(request, 'Horário excluído com sucesso!')

    return redirect('painel')


@login_required
def novo_agendamento(request):
    """Permite ao cliente escolher um horário disponível e agendar um serviço."""
    if not hasattr(request.user, 'perfil_cliente'):
        messages.error(request, 'Apenas clientes podem criar agendamentos.')
        return redirect('painel')

    if request.method == 'POST':
        form = AgendamentoForm(request.POST)
        if form.is_valid():
            agendamento = form.save(commit=False)
            agendamento.cliente = request.user.perfil_cliente
            agendamento.valor = agendamento.servico.valor_padrao
            # Grava o preço atual do serviço e reserva o horário na mesma operação.
            with transaction.atomic():
                agendamento.save()
                agendamento.horario.disponivel = False
                agendamento.horario.save(update_fields=['disponivel'])

            messages.success(request, 'Agendamento realizado com sucesso!')
            return redirect('painel')
    else:
        form = AgendamentoForm()

    return render(
        request,
        'barbearia/novo_agendamento.html',
        {
            'form': form,
            'titulo': 'Agendar Horário',
            'texto_botao': 'Confirmar Agendamento',
        },
    )


@login_required
def editar_agendamento(request, agendamento_id):
    """Permite ao cliente alterar o serviço ou remarcar para outro horário."""
    if not hasattr(request.user, 'perfil_cliente'):
        messages.error(request, 'Apenas clientes podem editar agendamentos.')
        return redirect('painel')

    agendamento = get_object_or_404(
        Agendamento,
        id=agendamento_id,
        cliente=request.user.perfil_cliente,
    )

    if agendamento.status != Agendamento.AGENDADO:
        messages.error(request, 'Apenas agendamentos em aberto podem ser editados.')
        return redirect('painel')

    horario_anterior = agendamento.horario

    if request.method == 'POST':
        form = AgendamentoForm(request.POST, instance=agendamento)
        if form.is_valid():
            agendamento = form.save(commit=False)
            agendamento.valor = agendamento.servico.valor_padrao
            with transaction.atomic():
                agendamento.save()

                # Alterar apenas o serviço mantém a reserva no horário atual.
                if agendamento.horario != horario_anterior:
                    horario_anterior.disponivel = True
                    horario_anterior.save(update_fields=['disponivel'])
                    agendamento.horario.disponivel = False
                    agendamento.horario.save(update_fields=['disponivel'])

            messages.success(request, 'Agendamento atualizado com sucesso!')
            return redirect('painel')
    else:
        form = AgendamentoForm(instance=agendamento)

    return render(
        request,
        'barbearia/novo_agendamento.html',
        {
            'form': form,
            'titulo': 'Editar Agendamento',
            'texto_botao': 'Salvar Alterações',
        },
    )


@login_required
def cancelar_agendamento(request, agendamento_id):
    """Permite ao cliente cancelar um agendamento e liberar o horário."""
    if not hasattr(request.user, 'perfil_cliente'):
        messages.error(request, 'Apenas clientes podem cancelar agendamentos.')
        return redirect('painel')

    agendamento = get_object_or_404(
        Agendamento,
        id=agendamento_id,
        cliente=request.user.perfil_cliente,
    )

    if agendamento.status != Agendamento.AGENDADO:
        messages.error(request, 'Apenas agendamentos em aberto podem ser cancelados.')
        return redirect('painel')

    if request.method == 'POST':
        # O cancelamento fica no histórico e o horário pode ser reservado de novo.
        with transaction.atomic():
            agendamento.status = Agendamento.CANCELADO
            agendamento.save(update_fields=['status'])
            agendamento.horario.disponivel = True
            agendamento.horario.save(update_fields=['disponivel'])

        messages.success(request, 'Agendamento cancelado e horário liberado!')

    return redirect('painel')


@login_required
def concluir_agendamento(request, agendamento_id):
    """Permite ao barbeiro concluir um atendimento e registrar observações."""
    if not hasattr(request.user, 'perfil_barbeiro'):
        messages.error(request, 'Apenas barbeiros podem concluir atendimentos.')
        return redirect('painel')

    agendamento = get_object_or_404(
        Agendamento,
        id=agendamento_id,
        horario__barbeiro=request.user.perfil_barbeiro,
    )

    if request.method == 'POST':
        if agendamento.status != Agendamento.AGENDADO:
            messages.warning(request, 'Este agendamento já foi finalizado.')
        else:
            agendamento.status = Agendamento.CONCLUIDO
            agendamento.observacoes = request.POST.get('observacoes', '').strip()
            agendamento.data_conclusao = timezone.now()
            agendamento.save()
            messages.success(request, 'Atendimento concluído com sucesso!')

    return redirect('painel')
