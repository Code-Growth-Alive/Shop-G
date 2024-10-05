from django.shortcuts import render
from django.http import HttpResponse
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from .models import Bill, BillRow
from .forms import BillForm, PaymentForm
from Stock.models import Piece
import json
from io import BytesIO
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

def all_orders(request):
    title = "Order"
    orders = Bill.objects.filter(validation=False).order_by('created_at')
    context = {'orders':orders, 'title':title}
    return render(request, 'manager/view.html', context)

def one_order(request, id):
    title = "Order"
    order = Bill.objects.filter(validation=False).get(id=id)
    orderrows = BillRow.objects.filter(bill=order)
    context = {'order':order, 'orderrows':orderrows, 'title':title}
    return render(request, 'manager/view.html', context)

def validate_order(request, id):
    order = Bill.objects.all().get(id=id)
    title = 'Payment Type'
    if request.method == 'POST':
        form = PaymentForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            order.validate_bill()
            return redirect('bill', id=id)
    else:
        form = PaymentForm(instance=order)

    context = {'order': order, 'title': title, 'form': form}
    return render(request, 'user/user.html', context)

@login_required(login_url="login")
def delete_order(request, id):
    obj = Bill.objects.all().get(id=id)
    obj.delete()
    return redirect('orders')

@login_required(login_url="login")
def delete_bill(request, id):
    obj = Bill.objects.all().get(id=id)
    obj.delete()
    return redirect('bills')

def all_bills(request):
    title = "Bill"
    bills = Bill.objects.filter(validation=True).order_by('created_at')
    context = {'bills':bills, 'title':title}
    return render(request, 'manager/view.html', context)

def one_bill(request, id):
    title = "Bill"
    bill = Bill.objects.filter(validation=True).get(id=id)
    billrows = BillRow.objects.filter(bill=bill)
    context = {'bill':bill, 'billrows':billrows, 'title':title}
    return render(request, 'manager/view.html', context)

@login_required(login_url="login")
def create_bill(request):
    items = Piece.objects.all()
    if request.method == 'POST':
        bill_form = BillForm(request.POST)
        if bill_form.is_valid():
            bill = bill_form.save()
            bill.compt = request.user
            bill.save()
            bill_row_forms = request.POST.get('bill_rows')
            bill_rows = json.loads(bill_row_forms)
            for bill_row in bill_rows:
                item = Piece.objects.get(id=int(bill_row.get('item')))
                quantity = int(bill_row.get('quantity'))
                if item.qte < quantity:
                    pass
                else:
                    BillRow.objects.create(bill=bill, item=item, quantity=quantity)
            return redirect('order', id=bill.id)
    else:
        bill_form = BillForm()
    return render(request, 'manager/view.html', {'bill_form': bill_form, 'items':items})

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
    content.append(Paragraph('<para align=center>Fier dde vous servir ! </para>', style_normal))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>N° Facture:</strong> {bill.number}', style_normal))
    content.append(Paragraph(f'<strong>Client:</strong> {bill.customer_name}', style_normal))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Cashier:</strong> {bill.compt}', style_normal))
    content.append(Paragraph(f'<strong>Date:</strong> {bill.created_at.date()}', style_normal))
    content.append(Spacer(1, 12))
    
    data = [['---', 'Qté', 'Prix_U', 'Prix_T']]  # Header row
    for item in billrows:
        data.append([item.get_item_name(), str(item.quantity), str(item.unit_price()), str(item.total_price())])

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
    content.append(Paragraph(f'<strong>Total: {bill.total_price()} $</strong>', styles['Heading2']))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Type de paiement:</strong> {bill.payement_type}', style_normal))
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