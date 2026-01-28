from rest_framework import viewsets
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import Client, Masina, Mecanic, Lucrare, Piesa, LucrarePiesa, Factura, TipOperatiune
from .serializers import (
    ClientSerializer, MasinaSerializer, MecanicSerializer, 
    LucrareSerializer, PiesaSerializer, LucrarePiesaSerializer, 
    FacturaSerializer, TipOperatiuneSerializer
)

# --- 1. LOGICA DE LOGIN CUSTOM (AICI ESTE SECRETUL) ---
class CustomTokenSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        # Aici fortam serverul sa ne spuna daca e Manager (Superuser)
        data['is_manager'] = self.user.is_superuser
        data['username'] = self.user.username
        return data

class CustomLoginView(TokenObtainPairView):
    serializer_class = CustomTokenSerializer

# --- 2. VIEW-URILE STANDARD (RESTUL APLICATIEI) ---
class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer

class MasinaViewSet(viewsets.ModelViewSet):
    queryset = Masina.objects.all()
    serializer_class = MasinaSerializer

class MecanicViewSet(viewsets.ModelViewSet):
    queryset = Mecanic.objects.all()
    serializer_class = MecanicSerializer

class LucrareViewSet(viewsets.ModelViewSet):
    queryset = Lucrare.objects.all()
    serializer_class = LucrareSerializer

class PiesaViewSet(viewsets.ModelViewSet):
    queryset = Piesa.objects.all()
    serializer_class = PiesaSerializer

class FacturaViewSet(viewsets.ModelViewSet):
    queryset = Factura.objects.all()
    serializer_class = FacturaSerializer

class TipOperatiuneViewSet(viewsets.ModelViewSet):
    queryset = TipOperatiune.objects.all()
    serializer_class = TipOperatiuneSerializer
    
class LucrarePiesaViewSet(viewsets.ModelViewSet):
    queryset = LucrarePiesa.objects.all()
    serializer_class = LucrarePiesaSerializer