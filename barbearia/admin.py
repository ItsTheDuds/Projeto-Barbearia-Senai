from django.contrib import admin
from .models import Cliente, Barbeiro, Servico, Disponibilidade, Agendamento, Historico

admin.site.register(Cliente)
admin.site.register(Barbeiro)
admin.site.register(Servico)
admin.site.register(Disponibilidade)
admin.site.register(Agendamento)
admin.site.register(Historico)
