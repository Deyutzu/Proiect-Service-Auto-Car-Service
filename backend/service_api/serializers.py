from rest_framework import serializers
from .models import Client, Masina, Mecanic, Lucrare, Piesa, LucrarePiesa, Factura,TipOperatiune
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = '__all__'

class MasinaSerializer(serializers.ModelSerializer):
    # Vrem sa vedem si detaliile clientului, nu doar ID-ul, dar pentru inceput lasam simplu
    class Meta:
        model = Masina
        fields = '__all__'

class MecanicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mecanic
        fields = '__all__'

class PiesaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Piesa
        fields = '__all__'

class LucrareSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lucrare
        fields = '__all__'

class LucrarePiesaSerializer(serializers.ModelSerializer):
    class Meta:
        model = LucrarePiesa
        fields = '__all__'

class FacturaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Factura
        fields = '__all__'

class TipOperatiuneSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipOperatiune
        fields = '__all__'

class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        
        # Adaugam campuri extra in raspunsul de login
        data['username'] = self.user.username
        data['is_manager'] = self.user.is_superuser # True daca e manager, False daca e mecanic
        
        return data