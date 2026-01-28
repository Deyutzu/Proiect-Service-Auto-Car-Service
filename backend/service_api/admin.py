from django.contrib import admin
from .models import Client, Masina, Mecanic, Lucrare, Piesa, LucrarePiesa, Factura,TipOperatiune

# Aici le spunem lui Django sa le afiseze in panou
admin.site.register(Client)
admin.site.register(Masina)
admin.site.register(Mecanic)
admin.site.register(Lucrare)
admin.site.register(Piesa)
admin.site.register(LucrarePiesa)
admin.site.register(Factura)
admin.site.register(TipOperatiune)