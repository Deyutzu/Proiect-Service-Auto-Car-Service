from django.db import models
from django.contrib.auth.models import User 
# Presupunem ca folosim modelul standard de User pentru roluri

# 1. Tabelul CLIENT
class Client(models.Model):
    # ClientID (PK) este generat automat de Django (id)
    nume = models.CharField(max_length=100)
    telefon = models.CharField(max_length=15, unique=True)
    email = models.EmailField(max_length=100, blank=True, null=True)
    adresa = models.CharField(max_length=200, blank=True, null=True)

    def __str__(self):
        return self.nume

# 2. Tabelul MECANIC
class Mecanic(models.Model):
    # MecanicID (PK) este generat automat de Django (id)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='mecanic_profile')
    nume = models.CharField(max_length=100)
    specializare = models.CharField(max_length=50) 
    nivel_experienta = models.CharField(max_length=20) 
    
    def __str__(self):
        return f"{self.nume} ({self.specializare})"

# 3. Tabelul MAȘINĂ
class Masina(models.Model):
    # MasinaID (PK) este generat automat de Django (id)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='masini')
    marca = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    an_fabricatie = models.SmallIntegerField()
    nr_inmatriculare = models.CharField(max_length=10, unique=True)
    serie_sasiu = models.CharField(max_length=17, unique=True)

    def __str__(self):
        return f"{self.marca} - {self.nr_inmatriculare}"

# 4. Tabelul PIESA
class Piesa(models.Model):
    # PiesaID (PK) este generat automat de Django (id)
    denumire = models.CharField(max_length=100)
    producator = models.CharField(max_length=100)
    pret_unitar = models.DecimalField(max_digits=8, decimal_places=2) 
    stoc = models.IntegerField()
    
    def __str__(self):
        return self.denumire
    
# 5. Tabelul LUCRARE
class Lucrare(models.Model):
    STATUS_CHOICES = [
        ('Programata', 'Programată'),
        ('InDesfasurare', 'În Desfășurare'),
        ('Finalizata', 'Finalizată'),
    ]

    # LucrareID (PK) este generat automat de Django (id)
    masina = models.ForeignKey(Masina, on_delete=models.CASCADE, related_name='lucrari')
    mecanic = models.ForeignKey(Mecanic, on_delete=models.SET_NULL, null=True, related_name='lucrari_atribuite')
    data_start = models.DateField()
    data_finalizare = models.DateField(blank=True, null=True)
    descriere_operatiuni = models.TextField()
    cost_manopera = models.DecimalField(max_digits=6, decimal_places=2)
    status_lucrare = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Programata')

    def __str__(self):
        return f"Lucrare #{self.id} pentru {self.masina.nr_inmatriculare}"

# 6. Tabelul Intermediar LUCRARE_PIESA
class LucrarePiesa(models.Model):
    lucrare = models.ForeignKey(Lucrare, on_delete=models.CASCADE)
    piesa = models.ForeignKey(Piesa, on_delete=models.CASCADE)
    cantitate = models.PositiveSmallIntegerField()
    
    # Cheie primara compusa (pe modelul M:N)
    class Meta:
        unique_together = ('lucrare', 'piesa')
        
    def __str__(self):
        return f"{self.piesa.denumire} x{self.cantitate} la Lucrare #{self.lucrare.id}"

# 7. Tabelul FACTURA
class Factura(models.Model):
    # FacturaID (PK) este generat automat de Django (id)
    lucrare = models.OneToOneField(Lucrare, on_delete=models.CASCADE, related_name='factura') 
    client = models.ForeignKey(Client, on_delete=models.PROTECT, related_name='facturi_emise') 
    data_emitere = models.DateField(auto_now_add=True) # Se seteaza automat la crearea facturii
    valoare_totala = models.DecimalField(max_digits=10, decimal_places=2)
    modalitate_plata = models.CharField(max_length=50)

    def __str__(self):
        return f"Factura #{self.id} ({self.valoare_totala} RON)"
    

# Catalog de servicii standard (ex: Schimb Ulei, Schimb Placute)
class TipOperatiune(models.Model):
    denumire = models.CharField(max_length=100)
    pret_manopera = models.DecimalField(max_digits=8, decimal_places=2)
    
    def __str__(self):
        return f"{self.denumire} ({self.pret_manopera} RON)"