from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    # Login e Logout prontos do Django
    path(
        'login/',
        auth_views.LoginView.as_view(template_name='barbearia/login.html'),
        name='login',
    ),
    path(
        'logout/',
        auth_views.LogoutView.as_view(next_page='login'),
        name='logout',
    ),
    # Painel e cadastro
    path('cadastro/', views.cadastro_cliente, name='cadastro_cliente'),
    path('', views.painel, name='painel'),
    # CRUD de horários (Barbeiro)
    path('horarios/novo/', views.novo_horario, name='novo_horario'),
    path(
        'horarios/editar/<int:horario_id>/',
        views.editar_horario,
        name='editar_horario',
    ),
    path(
        'horarios/excluir/<int:horario_id>/',
        views.excluir_horario,
        name='excluir_horario',
    ),
    # Fluxo de agendamentos (Cliente e Barbeiro)
    path('agendar/', views.novo_agendamento, name='novo_agendamento'),
    path(
        'agendamento/editar/<int:agendamento_id>/',
        views.editar_agendamento,
        name='editar_agendamento',
    ),
    path(
        'agendamento/cancelar/<int:agendamento_id>/',
        views.cancelar_agendamento,
        name='cancelar_agendamento',
    ),
    path(
        'concluir/<int:agendamento_id>/',
        views.concluir_agendamento,
        name='concluir_agendamento',
    ),
]