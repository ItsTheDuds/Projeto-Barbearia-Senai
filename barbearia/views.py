from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.models import User, Group
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Cliente, Barbeiro, Servico, Agendamento, Historico


# 1. CADASTRO DE CLIENTE (Cria User + Perfil Cliente + Adiciona ao Grupo 'Clientes')
def cadastro_cliente(request):
    if request.method == 'POST':
        nome = request.POST.get('nome')
        email = request.POST.get('email')
        telefone = request.POST.get('telefone')
        senha = request.POST.get('senha')

        if User.objects.filter(username=email).exists():
            messages.error(request, 'Este e-mail já está cadastrado.')
            return redirect('cadastro_cliente')

        # Cria o usuário de autenticação do Django
        user = User.objects.create_user(username=email, email=email, password=senha)
        
        # Adiciona ao grupo 'Clientes'
        grupo_clientes, _ = Group.objects.get_or_create(name='Clientes')
        user.groups.add(grupo_clientes)

        # Cria o perfil na tabela Cliente
        Cliente.objects.create(usuario=user, nome=nome, telefone=telefone, email=email)

        login(request, user)
        return redirect('painel')

    return render(request, 'barbearia/cadastro.html')


# 2. PAINEL PRINCIPAL (Separa automaticamente o que Barbeiro e Cliente veem)
@login_required
def painel(request):
    user = request.user

    # Se for BARBEIRO: vê apenas os clientes agendados com ele
    if user.groups.filter(name='Barbeiros').exists():
        barbeiro = user.perfil_barbeiro
        agendamentos = Agendamento.objects.filter(barbeiro=barbeiro).order_by('data_hora')
        return render(request, 'barbearia/painel_barbeiro.html', {
            'barbeiro': barbeiro,
            'agendamentos': agendamentos
        })

    # Se for CLIENTE: vê seus próprios agendamentos
    elif user.groups.filter(name='Clientes').exists():
        cliente = user.perfil_cliente
        agendamentos = Agendamento.objects.filter(cliente=cliente).order_by('-data_hora')
        return render(request, 'barbearia/painel_cliente.html', {
            'cliente': cliente,
            'agendamentos': agendamentos
        })

    # Caso seja o superusuário admin sem grupo
    return redirect('/admin/')


# 3. NOVO AGENDAMENTO (Cliente seleciona Barbeiro, Serviço e Data/Hora)
@login_required
def novo_agendamento(request):
    if request.method == 'POST':
        barbeiro_id = request.POST.get('barbeiro')
        servico_id = request.POST.get('servico')
        data_hora = request.POST.get('data_hora')

        barbeiro = get_object_or_404(Barbeiro, id=barbeiro_id)
        servico = get_object_or_404(Servico, id=servico_id)
        cliente = request.user.perfil_cliente

        # Verifica se o barbeiro já não está ocupado nesse horário exato
        if Agendamento.objects.filter(barbeiro=barbeiro, data_hora=data_hora, status='Agendado').exists():
            messages.error(request, 'Este barbeiro já possui um agendamento neste horário.')
            return redirect('novo_agendamento')

        Agendamento.objects.create(
            cliente=cliente,
            barbeiro=barbeiro,
            servico=servico,
            data_hora=data_hora,
            valor=servico.valor_padrao,  # Puxa o preço direto da tabela Servico
            status='Agendado'
        )
        messages.success(request, 'Agendamento realizado com sucesso!')
        return redirect('painel')

    barbeiros = Barbeiro.objects.filter(ativo=True)
    servicos = Servico.objects.all()
    return render(request, 'barbearia/novo_agendamento.html', {
        'barbeiros': barbeiros,
        'servicos': servicos
    })


# 4. CONCLUIR ATENDIMENTO (Barbeiro finaliza o corte e gera o registro no Histórico)
@login_required
def concluir_agendamento(request, agendamento_id):
    agendamento = get_object_or_404(Agendamento, id=agendamento_id)

    # Garante que apenas o barbeiro dono daquele horário pode concluir
    if request.user.groups.filter(name='Barbeiros').exists() and agendamento.barbeiro == request.user.perfil_barbeiro:
        if request.method == 'POST':
            observacoes = request.POST.get('observacoes', '')
            
            agendamento.status = 'Concluido'
            agendamento.save()

            # Cria o registro automático na tabela Historico
            Historico.objects.create(
                agendamento=agendamento,
                observacoes=observacoes
            )
            messages.success(request, 'Atendimento concluído e salvo no histórico!')

    return redirect('painel')
