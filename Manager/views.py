from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.utils.translation import gettext_lazy as _

from .models import Bill, BillRow
from .forms import BillForm, PaymentForm
from Stock.models import Piece
from User.models import Notification

import json
from io import BytesIO
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

def payment(request, id):
    bill = get_object_or_404(Bill, id=id)
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment_type = form.cleaned_data['payment_type']
            bill.payment_type = payment_type
            bill.save()
            Notification.objects.create(message=_(f"Le payement de la facture {bill.number} a été fait"), kind="success")
            return redirect('bill', id=bill.id)
    else:
        form = PaymentForm()
    
    return redirect('bill', id=bill.id)

@login_required(login_url="login")
def delete_bill(request, id):
    obj = Bill.objects.all().get(id=id)
    Notification.objects.create(message=_(f"La facture {obj.number} a été éffacée"), kind="error")
    obj.delete()
    return redirect('bills')

@login_required(login_url="login")
def all_bills(request):
    title = "Bills"
    bills_data = Bill.objects.all()
    paginator = Paginator(bills_data, 20)
    page_number = request.GET.get('page')
    bills = paginator.get_page(page_number)
    all = bills_data.count()
    unpaid = bills_data.filter(payment_type='Impayée').count()
    cash = bills_data.filter(payment_type='Cash').count()
    electronic = bills_data.filter(payment_type='Électronique').count()
    context = {'bills':bills, 'title':title, 'all':all, 'unpaid':unpaid, 'cash':cash, 'electronic':electronic}
    return render(request, 'manager/view.html', context)

@login_required(login_url="login")
def one_bill(request, id):
    title = "Bill"
    bill = Bill.objects.get(id=id)
    billrows = BillRow.objects.filter(bill=bill)
    form = PaymentForm()
    context = {'bill':bill, 'billrows':billrows, 'title':title, 'form':form}
    return render(request, 'manager/view.html', context)

@login_required(login_url="login")
def create_bill(request):
    title = "New Bill"
    items = Piece.objects.filter(qte__gt = 0)
    if request.method == 'POST':
        bill_form = BillForm(request.POST)
        if bill_form.is_valid():
            bill = bill_form.save()
            bill.compt = request.user
            bill.save()
            bill_row_forms = request.POST.get('bill_rows')
            bill_rows = json.loads(bill_row_forms)
            for bill_row in bill_rows:
                if bill_row.get('item') == 'Choisissez':
                    item = Piece.objects.get(id=int(bill_row.get('item')))
                    quantity = int(bill_row.get('quantity')) if bill_row.get('quantity') else 0 
                    unit_price = int(bill_row.get('unit_price')) if bill_row.get('unit_price') else 0
                    if item.qte < quantity:
                        Notification.objects.create(message=_(f"Le stock pour {item.name} n'est pas suffisant. Même si on en a besoin."), kind="warning")
                        pass
                    else:
                        BillRow.objects.create(bill=bill, item=item, quantity=quantity, unit_price=unit_price)
                        item.remove_stock(qte=quantity)
            Notification.objects.create(message=_(f"La facture: {bill.number} a été créée."), kind="success")
            return redirect('bill', id=bill.id)
    else:
        bill_form = BillForm()
    return render(request, 'manager/view.html', {'bill_form': bill_form, 'items':items, 'title': title})

@login_required(login_url="login")
def generate_bill_pdf(request, id):
    bill = Bill.objects.get(id=id)
    billrows = BillRow.objects.filter(bill=bill)
    
    # Create a buffer to store PDF
    buffer = BytesIO()

    # Create a canvas
    page_width, page_height = 58 * mm, 297 * mm  # Width = 58mm, Height = Content height

    # Create a ReportLab PDF document
    c = SimpleDocTemplate(buffer, pagesize=(page_width, page_height), rightMargin=2, leftMargin=2, topMargin=5, bottomMargin=5)
    content = []
    
    # Create a stylesheet
    styles = getSampleStyleSheet()
    style_heading = styles['Heading2']
    style_normal = styles['Normal']

    content.append(Paragraph('<para align=center><strong>SUPER ATELIER TECHNIQUE</strong></para>', style_normal))
    content.append(Paragraph('<para align=center>Chez OWEN</para>', style_normal))
    content.append(Paragraph('<para align=center>TEL: +243997734760, 994641902</para>', style_normal))
    content.append(Paragraph('<para align=center>------------------------------------------</para>', style_normal))
    content.append(Paragraph('<para align=center><strong>Facture</strong></para>', style_normal))
    content.append(Paragraph('<para align=center>Fier de vous servir ! </para>', style_normal))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>N° Facture:</strong> {bill.number}', style_normal))
    content.append(Paragraph(f'<strong>Client:</strong> {bill.customer_name}', style_normal))
    content.append(Paragraph(f'<strong>Adresse:</strong> {bill.customer_address}', style_normal))
    content.append(Paragraph(f'<strong>Téléphone:</strong> {bill.customer_phone}', style_normal))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Cashier:</strong> {bill.compt}', style_normal))
    content.append(Paragraph(f'<strong>Date:</strong> {bill.created_at.date()}', style_normal))
    content.append(Spacer(1, 12))
    
    data = [['---', 'Qté', 'Prix_U', 'Prix_T']]  # Header row
    for item in billrows:
        data.append([item.get_item_name(), str(item.quantity), str(item.unit_price), str(item.total_price())])

    # Table style
    table_style = TableStyle([('BACKGROUND', (0, 0), (-1, 0), '#c0c0c0'),
                              ('TEXTCOLOR', (0, 0), (-1, 0), '#000000'),
                              ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                              ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                              ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                              ('BACKGROUND', (0, 1), (-1, -1), '#f0f0f0'),
                              ('GRID', (0, 0), (-1, -1), 1, '#ffffff'),
                              ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                              ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                              ('GRID', (0, 0), (-1, 0), 1, '#000000'),
                              ('FONTSIZE', (0, 0), (-1, -1), 8)])

    # Create table
    billrows_table = Table(data)
    billrows_table.setStyle(table_style)
    content.append(billrows_table)
    
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Total: {bill.total_price()} $</strong>', styles['Heading2']))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Type de paiement:</strong> {bill.payment_type}', style_normal))
    content.append(Spacer(1, 12))
    content.append(Paragraph('<para align=center>Merci beaucoup de nous faire confiance !</para>', style_normal))

    c.build(content)

    # Get the PDF content from the buffer
    pdf_content = buffer.getvalue()
    buffer.close()

    # Return the PDF content with a response
    response = HttpResponse(pdf_content, content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="bill.pdf"'  # Open PDF in the browser
    return response

def generate_order_pdf(request, id):
    bill = Bill.objects.get(id=id)
    billrows = BillRow.objects.filter(bill=bill)
    
    if bill.validation:
        val = 'Payé'
    else:
        val = 'Non Payé'
        
    
    # Create a buffer to store PDF
    buffer = BytesIO()

    # Create a canvas
    page_width, page_height = 58 * mm, 297 * mm  # Width = 58mm, Height = Content height

    # Create a ReportLab PDF document
    c = SimpleDocTemplate(buffer, pagesize=(page_width, page_height), rightMargin=2, leftMargin=2, topMargin=5, bottomMargin=5)
    content = []
    
    # Create a stylesheet
    styles = getSampleStyleSheet()
    style_heading = styles['Heading2']
    style_normal = styles['Normal']

    content.append(Paragraph('<para align=center><strong>SUPER ATELIER TECHNIQUE</strong></para>', style_heading))
    content.append(Paragraph('<para align=center>Commande de Service</para>', style_heading))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>N° Facture:</strong> {bill.number}', style_normal))
    content.append(Paragraph(f'<strong>Client:</strong> {bill.customer_name}', style_normal))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Agent:</strong> {bill.compt.get_id()}', style_normal))
    content.append(Paragraph(f'<strong>Date:</strong> {bill.created_at.date()}', style_normal))
    content.append(Spacer(1, 12))
    
    data = [['---', 'Qté']]  # Header row
    for item in billrows:
        data.append([item.get_item_name(), str(item.quantity)])

    # Table style
    table_style = TableStyle([('BACKGROUND', (0, 0), (-1, 0), '#c0c0c0'),
                              ('TEXTCOLOR', (0, 0), (-1, 0), '#000000'),
                              ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                              ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                              ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                              ('BACKGROUND', (0, 1), (-1, -1), '#f0f0f0'),
                              ('GRID', (0, 0), (-1, -1), 1, '#ffffff'),
                              ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                              ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                              ('GRID', (0, 0), (-1, 0), 1, '#000000')])

    # Create table
    billrows_table = Table(data)
    billrows_table.setStyle(table_style)
    content.append(billrows_table)
    
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>State: </strong> {val}', style_normal))
    content.append(Spacer(1, 12))
    content.append(Paragraph('<strong>Items</strong>', style_normal))
    content.append(Paragraph(f'<strong>{bill.total_items()}</strong>', style_normal))
    content.append(Paragraph('<strong>Quantity</strong>', style_normal))
    content.append(Paragraph(f'<strong>{bill.total_quantity()}</strong>', style_normal))

    c.build(content)

    # Get the PDF content from the buffer
    pdf_content = buffer.getvalue()
    buffer.close()

    # Return the PDF content with a response
    response = HttpResponse(pdf_content, content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="bill.pdf"'  # Open PDF in the browser
    return response