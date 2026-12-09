from django import forms
from django.contrib.auth.models import User
from django.db.models import Q

from .models import Agendamento, Cliente, Horario


class CadastroClienteForm(forms.Form):
    """Formulário para validação do cadastro de novos clientes."""

    usuario = forms.CharField(
        label='Usuário (para login)',
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )
    nome = forms.CharField(
        label='Nome Completo',
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )
    telefone = forms.CharField(
        label='Telefone',
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )
    email = forms.EmailField(
        label='E-mail',
        widget=forms.EmailInput(attrs={'class': 'form-control'}),
    )
    senha = forms.CharField(
        label='Senha',
        min_length=6,
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
    )

    def clean_usuario(self):
        """Impede espaços e nomes de usuário duplicados."""
        usuario = self.cleaned_data['usuario'].lower()
        if ' ' in usuario:
            raise forms.ValidationError('O usuário não pode conter espaços.')
        if User.objects.filter(username=usuario).exists():
            raise forms.ValidationError('Este nome de usuário já está em uso.')
        return usuario

    def clean_email(self):
        """Impede o cadastro de dois clientes com o mesmo e-mail."""
        email = self.cleaned_data['email'].lower()
        if Cliente.objects.filter(email=email).exists():
            raise forms.ValidationError('Este e-mail já está cadastrado.')
        return email


class HorarioForm(forms.ModelForm):
    """Formulário para o barbeiro cadastrar ou editar seus horários."""

    class Meta:
        model = Horario
        fields = ['data_hora']
        labels = {
            'data_hora': 'Data e Hora de Atendimento',
        }
        widgets = {
            'data_hora': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local', 'class': 'form-control'},
            ),
        }

    def __init__(self, *args, barbeiro=None, **kwargs):
        """Recebe o barbeiro autenticado para validar horários duplicados."""
        super().__init__(*args, **kwargs)
        self.barbeiro = barbeiro
        # O navegador envia o valor do datetime-local neste formato.
        self.fields['data_hora'].input_formats = ('%Y-%m-%dT%H:%M',)

    def clean_data_hora(self):
        """Impede que o mesmo barbeiro cadastre dois horários idênticos."""
        data_hora = self.cleaned_data['data_hora']
        if self.barbeiro:
            duplicado = Horario.objects.filter(
                barbeiro=self.barbeiro,
                data_hora=data_hora,
            )
            if self.instance.pk:
                # Na edição, o horário atual não conta como duplicado.
                duplicado = duplicado.exclude(pk=self.instance.pk)
            if duplicado.exists():
                raise forms.ValidationError(
                    'Você já cadastrou este horário na sua agenda.'
                )
        return data_hora


class AgendamentoForm(forms.ModelForm):
    """Formulário para o cliente agendar ou remarcar um horário disponível."""

    class Meta:
        model = Agendamento
        fields = ['horario', 'servico']
        labels = {
            'horario': 'Horário Disponível',
            'servico': 'Serviço',
        }
        widgets = {
            'horario': forms.Select(attrs={'class': 'form-select'}),
            'servico': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        """Lista apenas horários disponíveis (e o atual em caso de edição)."""
        super().__init__(*args, **kwargs)
        filtro = Q(disponivel=True, barbeiro__ativo=True)
        if self.instance.pk and self.instance.horario_id:
            # O cliente pode trocar só o serviço e manter a própria reserva.
            filtro |= Q(pk=self.instance.horario_id)

        self.fields['horario'].queryset = (
            Horario.objects.filter(filtro)
            .select_related('barbeiro')
        )

    def clean_horario(self):
        """Confirma que o horário escolhido continua disponível."""
        horario = self.cleaned_data['horario']
        mesmo_horario = (
            self.instance.pk and horario.pk == self.instance.horario_id
        )
        if not horario.disponivel and not mesmo_horario:
            raise forms.ValidationError(
                'Este horário acabou de ser reservado. Escolha outro.'
            )
        return horario
