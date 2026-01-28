from django.http import HttpResponse
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
import io

# --- IMPORTURI PENTRU DESIGN AVANSAT (PLATYPUS) ---
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm

from .models import Client, Masina, Lucrare, Piesa, Factura, Mecanic

# =========================================================
# === MOTOR GRAFIC AVANSAT (Design ca la Factură) ===
# =========================================================

def header_footer(canvas, doc):
    """ Aceasta functie deseneaza Antetul si Footer-ul pe FIECARE pagina """
    canvas.saveState()
    
    # --- ANTET (HEADER) ---
    # Titlu Service
    canvas.setFont('Helvetica-Bold', 18)
    canvas.drawString(2 * cm, A4[1] - 2 * cm, "SERVICE AUTO EXPERT")
    
    # Detalii Firma (Stanga sub titlu)
    canvas.setFont('Helvetica', 10)
    canvas.drawString(2 * cm, A4[1] - 2.5 * cm, "Str. Mecanicilor Nr. 1, Tg.Lapus")
    canvas.drawString(2 * cm, A4[1] - 2.9 * cm, "CUI: RO123456 | Reg.Com: J40/111/2020")
    canvas.drawString(2 * cm, A4[1] - 3.3 * cm, "Tel: 0722 000 000 | Email: office@service.ro")
    
    # Linie separatoare Header
    canvas.setLineWidth(1)
    canvas.line(2 * cm, A4[1] - 3.5 * cm, A4[0] - 2 * cm, A4[1] - 3.5 * cm)
    
    # Data generarii (Dreapta sus)
    canvas.setFont('Helvetica-Bold', 10)
    canvas.drawRightString(A4[0] - 2 * cm, A4[1] - 2 * cm, "RAPORT GENERAT")
    canvas.setFont('Helvetica', 10)
    canvas.drawRightString(A4[0] - 2 * cm, A4[1] - 2.5 * cm, timezone.now().strftime('%d-%m-%Y %H:%M'))

    # --- FOOTER (JOS) ---
    canvas.line(2 * cm, 2 * cm, A4[0] - 2 * cm, 2 * cm)
    canvas.setFont('Helvetica-Oblique', 9)
    canvas.drawString(2 * cm, 1.5 * cm, "Document generat automat din platforma Service Auto Manager.")
    
    # Numarul Paginii
    canvas.drawRightString(A4[0] - 2 * cm, 1.5 * cm, f"Pagina {doc.page}")
    
    canvas.restoreState()

def genereaza_pdf(titlu_raport, lista_date, nume_fisier="raport.pdf"):
    """ 
    Genereaza un PDF stilizat folosind tabele si stiluri.
    lista_date: poate fi o lista simpla de string-uri SAU o lista de liste (pentru coloane)
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=4*cm, bottomMargin=3*cm)
    
    elements = []
    styles = getSampleStyleSheet()

    # 1. Titlul Raportului (Centrat)
    title_style = ParagraphStyle(
        'RaportTitle',
        parent=styles['Heading2'],
        alignment=1, # Centrat
        fontSize=14,
        spaceAfter=20,
        textColor=colors.darkblue
    )
    elements.append(Paragraph(f"RAPORT: {titlu_raport.upper()}", title_style))

    # 2. Pregatirea Datelor pentru Tabel
    # Convertim lista de string-uri intr-un format compatibil cu Tabelul
    data_table = []
    
    # Header Tabel
    data_table.append(['Nr.', 'Detalii Înregistrare']) # Cap de tabel

    if not lista_date:
        data_table.append(['-', 'Nu există date disponibile pentru această perioadă.'])
    else:
        for idx, linie in enumerate(lista_date, 1):
            # Verificam daca linia e text simplu sau lista
            if isinstance(linie, str):
                # Folosim Paragraph pentru a permite textului sa treaca pe randul urmator daca e lung
                text_cell = Paragraph(linie, styles['Normal'])
                data_table.append([str(idx), text_cell])
            else:
                data_table.append([str(idx)] + list(linie))

    # 3. Crearea si Stilizarea Tabelului
    t = Table(data_table, colWidths=[1.5*cm, 15.5*cm])
    
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),       # Header Albastru Inchis
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),      # Text Header Alb
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),         # Fundal Default
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),           # Linii subtiri gri
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.white]), # Zebra (Gri/Alb)
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    
    elements.append(t)

    # 4. Construirea PDF-ului
    doc.build(elements, onFirstPage=header_footer, onLaterPages=header_footer)

    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{nume_fisier}"'
    return response

# =========================================================
# === CATEGORIA 1: CLIENȚI ===
# =========================================================

def r01_lista_clienti(request):
    # Exemplu de formatare mai curata
    data = [f"Client: {c.nume}  |  Telefon: {c.telefon}  |  Email: {c.email or '-'}" for c in Client.objects.all().order_by('nume')]
    return genereaza_pdf("Lista Completa Clienti", data, "01_clienti.pdf")

def r02_clienti_fara_email(request):
    objs = Client.objects.filter(Q(email__isnull=True) | Q(email=''))
    data = [f"Nume: {c.nume} - Necesită actualizare date contact" for c in objs]
    return genereaza_pdf("Clienti fara Email", data, "02_fara_email.pdf")

def r03_top_clienti_flota(request):
    objs = Client.objects.annotate(nr_masini=Count('masini')).filter(nr_masini__gt=1).order_by('-nr_masini')
    data = [f"Client: {c.nume}  ->  Deține {c.nr_masini} autovehicule" for c in objs]
    return genereaza_pdf("Top Clienti (Flota)", data, "03_clienti_flota.pdf")

# =========================================================
# === CATEGORIA 2: MAȘINI ===
# =========================================================

def r04_lista_masini(request):
    data = [f"{m.marca} {m.model} | {m.nr_inmatriculare} | VIN: {m.serie_sasiu}" for m in Masina.objects.all()]
    return genereaza_pdf("Parc Auto Complet", data, "04_masini.pdf")

def r05_masini_vechi(request):
    objs = Masina.objects.filter(an_fabricatie__lt=2015).order_by('an_fabricatie')
    data = [f"An: {m.an_fabricatie} | {m.marca} {m.model} | {m.nr_inmatriculare}" for m in objs]
    return genereaza_pdf("Masini Vechi (<2015)", data, "05_masini_vechi.pdf")

def r06_masini_dacia(request):
    objs = Masina.objects.filter(marca__icontains='Dacia')
    data = [f"{m.model} | {m.nr_inmatriculare} | Proprietar ID: {m.client.id}" for m in objs]
    return genereaza_pdf("Evidenta Marca Dacia", data, "06_dacia.pdf")

# =========================================================
# === CATEGORIA 3: LUCRĂRI & SERVICE ===
# =========================================================

def r07_lucrari_active(request):
    objs = Lucrare.objects.filter(status_lucrare='InDesfasurare')
    data = [f"Lucrare #{l.id} | Auto: {l.masina.nr_inmatriculare} | Mecanic: {l.mecanic.nume}" for l in objs]
    return genereaza_pdf("Lucrari in Desfasurare", data, "07_active.pdf")

def r08_lucrari_finalizate(request):
    objs = Lucrare.objects.filter(status_lucrare='Finalizata')
    data = [f"Finalizat: {l.data_start} | {l.descriere_operatiuni} | Cost: {l.cost_manopera} RON" for l in objs]
    return genereaza_pdf("Istoric Finalizate", data, "08_finalizate.pdf")

def r09_cele_mai_scumpe_manopere(request):
    objs = Lucrare.objects.order_by('-cost_manopera')[:5]
    data = [f"{l.cost_manopera} RON | {l.descriere_operatiuni} (Auto: {l.masina.nr_inmatriculare})" for l in objs]
    return genereaza_pdf("Top 5 Manopere Scumpe", data, "09_scumpe.pdf")

def r10_lucrari_recente(request):
    data_limita = timezone.now().date() - timedelta(days=30)
    objs = Lucrare.objects.filter(data_start__gte=data_limita)
    data = [f"Data: {l.data_start} | Auto: {l.masina.nr_inmatriculare} | Status: {l.status_lucrare}" for l in objs]
    return genereaza_pdf("Lucrari (Ultimele 30 zile)", data, "10_recente.pdf")

# =========================================================
# === CATEGORIA 4: MECANICI ===
# =========================================================

def r11_top_mecanici_activitate(request):
    objs = Mecanic.objects.annotate(nr=Count('lucrari_atribuite')).order_by('-nr')
    data = [f"Mecanic: {m.nume} | Total Lucrări: {m.nr} | Specializare: {m.specializare}" for m in objs]
    return genereaza_pdf("Productivitate Mecanici", data, "11_top_mecanici.pdf")

def r12_mecanici_specializare_motor(request):
    objs = Mecanic.objects.filter(specializare__icontains='Motor')
    data = [f"{m.nume} ({m.nivel_experienta}) - Specializare: {m.specializare}" for m in objs]
    return genereaza_pdf("Specialisti Motor", data, "12_motoristi.pdf")

# =========================================================
# === CATEGORIA 5: PIESE & STOC ===
# =========================================================

def r13_stoc_critic(request):
    objs = Piesa.objects.filter(stoc__lt=5)
    data = [f"PIESA: {p.denumire} | Producator: {p.producator} | STOC: {p.stoc} buc" for p in objs]
    return genereaza_pdf("ALERTA STOC CRITIC", data, "13_stoc_critic.pdf")

def r14_valoare_stoc(request):
    total = 0
    linii = []
    for p in Piesa.objects.all():
        val = p.pret_unitar * p.stoc
        total += val
        linii.append(f"{p.denumire}: {p.stoc} buc x {p.pret_unitar} RON = {val} RON")
    
    linii.append(f"VALOARE TOTALĂ MAGAZIE: {total} RON")
    return genereaza_pdf("Valoare Inventar", linii, "14_inventar.pdf")

def r15_piese_scumpe(request):
    objs = Piesa.objects.filter(pret_unitar__gt=500)
    data = [f"{p.denumire} ({p.producator}) - Preț: {p.pret_unitar} RON" for p in objs]
    return genereaza_pdf("Piese Premium (>500 RON)", data, "15_piese_scumpe.pdf")

# =========================================================
# === CATEGORIA 6: FINANCIAR ===
# =========================================================

def r16_venituri_totale(request):
    suma = Factura.objects.aggregate(Sum('valoare_totala'))['valoare_totala__sum'] or 0
    return genereaza_pdf("Total Incasari", [f"Suma totală încasată în service: {suma} RON"], "16_venit_total.pdf")

def r17_plati_cash(request):
    suma = Factura.objects.filter(modalitate_plata='Cash').aggregate(Sum('valoare_totala'))['valoare_totala__sum'] or 0
    return genereaza_pdf("Incasari Numerar (Cash)", [f"Total Cash: {suma} RON"], "17_cash.pdf")

def r18_plati_card(request):
    suma = Factura.objects.filter(modalitate_plata='Card').aggregate(Sum('valoare_totala'))['valoare_totala__sum'] or 0
    return genereaza_pdf("Incasari Card Bancar", [f"Total Card: {suma} RON"], "18_card.pdf")

def r19_top_facturi(request):
    objs = Factura.objects.order_by('-valoare_totala')[:5]
    data = [f"Factura F-{f.id} | Data: {f.data_emitere} | Valoare: {f.valoare_totala} RON" for f in objs]
    return genereaza_pdf("Top 5 Cele mai mari facturi", data, "19_top_facturi.pdf")

def r20_facturi_azi(request):
    azi = timezone.now().date()
    objs = Factura.objects.filter(data_emitere=azi)
    data = [f"F-{f.id} | Client ID: {f.client.id} | {f.valoare_totala} RON" for f in objs]
    if not data: data = ["Nicio factură emisă astăzi."]
    return genereaza_pdf("Facturi Emise Azi", data, "20_azi.pdf")

# =========================================================
# === CATEGORIA 7: DIVERSE ===
# =========================================================

def r21_media_cost_manopera(request):
    media = Lucrare.objects.aggregate(Avg('cost_manopera'))['cost_manopera__avg'] or 0
    return genereaza_pdf("Statistica Manopera", [f"Costul mediu pe lucrare este: {media:.2f} RON"], "21_media.pdf")

def r22_piese_bosch(request):
    objs = Piesa.objects.filter(producator__icontains='Bosch')
    data = [f"{p.denumire} | Stoc: {p.stoc} | Preț: {p.pret_unitar}" for p in objs]
    return genereaza_pdf("Catalog Piese Bosch", data, "22_bosch.pdf")

def r23_masini_noi(request):
    objs = Masina.objects.filter(an_fabricatie__gte=2020)
    data = [f"{m.marca} {m.model} | An: {m.an_fabricatie} | {m.nr_inmatriculare}" for m in objs]
    return genereaza_pdf("Masini Noi (2020+)", data, "23_masini_noi.pdf")

def r24_clienti_gmail(request):
    objs = Client.objects.filter(email__icontains='@gmail.com')
    data = [f"{c.nume} | Email: {c.email}" for c in objs]
    return genereaza_pdf("Clienti cu Gmail", data, "24_gmail.pdf")

def r25_numar_total_masini(request):
    nr = Masina.objects.count()
    return genereaza_pdf("Statistica Parc Auto", [f"Total vehicule înregistrate: {nr}"], "25_count_masini.pdf")

# --- ADĂUGARE PENTRU A ATINGE 30 DE QUERY-URI ---

def r26_pret_mediu_piese(request):
    media = Piesa.objects.aggregate(Avg('pret_unitar'))['pret_unitar__avg'] or 0
    return genereaza_pdf("Statistica Preturi", [f"Prețul mediu al unei piese în stoc: {media:.2f} RON"], "26_pret_mediu.pdf")

def r27_total_manopera_estimata(request):
    # Suma totală a manoperei la lucrările care NU sunt încă finalizate
    suma = Lucrare.objects.filter(status_lucrare='Programata').aggregate(Sum('cost_manopera'))['cost_manopera__sum'] or 0
    return genereaza_pdf("Venituri Estimate (Viitor)", [f"Valoare manoperă lucrări programate: {suma} RON"], "27_viitor.pdf")

def r28_clienti_bucuresti(request):
    # Clienții care au 'Maramures' la adresă
    objs = Client.objects.filter(adresa__icontains='Maramures')
    data = [f"{c.nume} - {c.adresa}" for c in objs]
    if not data: data = ["Niciun client din Maramures găsit."]
    return genereaza_pdf("Clienti din Maramures", data, "28_MM.pdf")

def r29_mecanici_fara_lucrari(request):
    # Mecanici care nu au nicio lucrare asignată (lenesi sau noi)
    objs = Mecanic.objects.annotate(nr=Count('lucrari_atribuite')).filter(nr=0)
    data = [f"{m.nume} - Disponibil (0 lucrări)" for m in objs]
    if not data: data = ["Toți mecanicii au de lucru!"]
    return genereaza_pdf("Mecanici Disponibili (Fara lucrari)", data, "29_liberi.pdf")

def r30_lucrari_dacia(request):
    # Join intre Lucrare si Masina (Doar lucrari pe Dacia)
    objs = Lucrare.objects.filter(masina__marca__icontains='Dacia')
    data = [f"Lucrare #{l.id} la {l.masina.model} - {l.descriere_operatiuni}" for l in objs]
    return genereaza_pdf("Istoric Service DACIA", data, "30_lucrari_dacia.pdf")