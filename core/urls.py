from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    # A página inicial e as demais rotas da barbearia ficam no aplicativo.
    path('', include('barbearia.urls')),
]
