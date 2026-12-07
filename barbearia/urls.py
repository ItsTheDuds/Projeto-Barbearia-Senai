from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Login e Logout prontos do Django
    path('login/', auth_views.LoginView.as_view(template_name='barbearia/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),

    # Rotas do sistema
    path('cadastro/', views.cadastro_cliente, name='cadastro_cliente'),
    path('', views.painel, name='painel'),
    path('agendar/', views.novo_agendamento, name='novo_agendamento'),
    path('concluir/<int:agendamento_id>/', views.concluir_agendamento, name='concluir_agendamento'),
]
