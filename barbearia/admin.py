from django.contrib import admin

from .models import Agendamento, Barbeiro, Cliente, Horario, Servico

admin.site.register(Cliente)
admin.site.register(Barbeiro)
admin.site.register(Servico)
admin.site.register(Horario)
admin.site.register(Agendamento)