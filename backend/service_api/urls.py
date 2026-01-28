from django.urls import path, include
from rest_framework.routers import DefaultRouter

# 1. Importam View-urile normale + Login-ul nostru Custom
from .views import (
    ClientViewSet, MasinaViewSet, MecanicViewSet, 
    LucrareViewSet, PiesaViewSet, FacturaViewSet, TipOperatiuneViewSet,
    CustomLoginView  # <--- ASTA ESTE CEL IMPORTANT
)

# 2. Importam TOATE rapoartele
from .reports import (
    r01_lista_clienti, r02_clienti_fara_email, r03_top_clienti_flota,
    r04_lista_masini, r05_masini_vechi, r06_masini_dacia,
    r07_lucrari_active, r08_lucrari_finalizate, r09_cele_mai_scumpe_manopere, r10_lucrari_recente,
    r11_top_mecanici_activitate, r12_mecanici_specializare_motor,
    r13_stoc_critic, r14_valoare_stoc, r15_piese_scumpe,
    r16_venituri_totale, r17_plati_cash, r18_plati_card, r19_top_facturi, r20_facturi_azi,
    r21_media_cost_manopera, r22_piese_bosch, r23_masini_noi, r24_clienti_gmail, r25_numar_total_masini,
    r26_pret_mediu_piese, r27_total_manopera_estimata, r28_clienti_maramures,
    r29_mecanici_fara_lucrari, r30_lucrari_dacia
)

router = DefaultRouter()
router.register(r'clienti', ClientViewSet)
router.register(r'masini', MasinaViewSet)
router.register(r'mecanici', MecanicViewSet)
router.register(r'lucrari', LucrareViewSet)
router.register(r'piese', PiesaViewSet)
router.register(r'facturi', FacturaViewSet)
router.register(r'tipuri-operatiuni', TipOperatiuneViewSet)

urlpatterns = [
    # Rutele standard API (CRUD)
    path('', include(router.urls)),

    # --- RUTA DE LOGIN CORECTA ---
    # Aceasta foloseste CustomLoginView care trimite { "is_manager": true }
    path('login/', CustomLoginView.as_view(), name='login'),

    # --- RUTE RAPOARTE PDF ---
    path('rapoarte/01/', r01_lista_clienti),
    path('rapoarte/02/', r02_clienti_fara_email),
    path('rapoarte/03/', r03_top_clienti_flota),
    path('rapoarte/04/', r04_lista_masini),
    path('rapoarte/05/', r05_masini_vechi),
    path('rapoarte/06/', r06_masini_dacia),
    path('rapoarte/07/', r07_lucrari_active),
    path('rapoarte/08/', r08_lucrari_finalizate),
    path('rapoarte/09/', r09_cele_mai_scumpe_manopere),
    path('rapoarte/10/', r10_lucrari_recente),
    path('rapoarte/11/', r11_top_mecanici_activitate),
    path('rapoarte/12/', r12_mecanici_specializare_motor),
    path('rapoarte/13/', r13_stoc_critic),
    path('rapoarte/14/', r14_valoare_stoc),
    path('rapoarte/15/', r15_piese_scumpe),
    path('rapoarte/16/', r16_venituri_totale),
    path('rapoarte/17/', r17_plati_cash),
    path('rapoarte/18/', r18_plati_card),
    path('rapoarte/19/', r19_top_facturi),
    path('rapoarte/20/', r20_facturi_azi),
    path('rapoarte/21/', r21_media_cost_manopera),
    path('rapoarte/22/', r22_piese_bosch),
    path('rapoarte/23/', r23_masini_noi),
    path('rapoarte/24/', r24_clienti_gmail),
    path('rapoarte/25/', r25_numar_total_masini),
    path('rapoarte/26/', r26_pret_mediu_piese),
    path('rapoarte/27/', r27_total_manopera_estimata),
    path('rapoarte/28/', r28_clienti_maramures),
    path('rapoarte/29/', r29_mecanici_fara_lucrari),
    path('rapoarte/30/', r30_lucrari_dacia),

]