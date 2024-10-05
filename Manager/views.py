from django.shortcuts import render
from django.http import HttpResponse
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from .models import Bill, BillRow
from .forms import BillForm, PaymentForm
from Stock.models import Item
import json
from io import BytesIO
from reportlab.pdfgen import canvas

def all_orders(request):
    title = "Order"
    orders = Bill.objects.filter(validation=False).order_by('created_at')
    context = {'orders':orders, 'title':title}
    return render(request, 'restau/view.html', context)

def one_order(request, id):
    title = "Order"
    order = Bill.objects.filter(validation=False).get(id=id)
    orderrows = BillRow.objects.filter(bill=order)
    context = {'order':order, 'orderrows':orderrows, 'title':title}
    return render(request, 'restau/view.html', context)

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
    return render(request, 'restau/view.html', context)

def one_bill(request, id):
    title = "Bill"
    bill = Bill.objects.filter(validation=True).get(id=id)
    billrows = BillRow.objects.filter(bill=bill)
    context = {'bill':bill, 'billrows':billrows, 'title':title}
    return render(request, 'restau/view.html', context)

@login_required(login_url="login")
def create_bill(request):
    items = Item.objects.all()
    if request.method == 'POST':
        bill_form = BillForm(request.POST)
        if bill_form.is_valid():
            bill = bill_form.save()
            bill.compt = request.user
            bill.save()
            bill_row_forms = request.POST.get('bill_rows')
            bill_rows = json.loads(bill_row_forms)
            for bill_row in bill_rows:
                item = Item.objects.get(id=int(bill_row.get('item')))
                quantity = int(bill_row.get('quantity'))
                BillRow.objects.create(bill=bill, item=item, quantity=quantity)
            return redirect('order', id=bill.id)
    else:
        bill_form = BillForm()
    return render(request, 'restau/create_bill.html', {'bill_form': bill_form, 'items':items})

###########################################################################################################
# export a bill on a pdf file width 57 mm
###########################################################################################################

# without html file
'''
from django.http import HttpResponse
from weasyprint import HTML
import tempfile
import os

def generate_bill_pdf(request):
    # Create HTML content for the bill
    html_content = """
    <html>
    <head>
        <title>Bill</title>
        <style>
            /* Your CSS styles for the bill */
            @page {
                size: 57mm;
            }
            /* Add more styles as needed */
        </style>
    </head>
    <body>
        <div class="bill">
            <!-- Your bill content here -->
            <h1>Bill</h1>
            <p>Invoice number: {{ invoice_number }}</p>
            <p>Amount: ${{ amount }}</p>
            <!-- Add more bill content -->
        </div>
    </body>
    </html>
    """

    # Create a temporary file to store the PDF content
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')

    # Convert HTML content to PDF
    HTML(string=html_content).write_pdf(temp_file.name)

    # Serve the PDF content directly to the user's browser
    with open(temp_file.name, 'rb') as f:
        pdf_content = f.read()

    # Delete the temporary file
    os.unlink(temp_file.name)

    # Return the PDF content with a response
    response = HttpResponse(pdf_content, content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="bill.pdf"'

    return response
'''
# with a html file
'''
def generate_bill_pdf(request):
    # Render the HTML template with bill data
    template = get_template('restau/print_bill.html')
    context = {'invoice_number': 'INV001', 'amount': 100}  # Example data
    html_content = template.render(context)

    # Create a temporary file to store the PDF content
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')

    # Convert HTML content to PDF
    HTML(string=html_content).write_pdf(temp_file.name)

    # Serve the PDF content directly to the user's browser
    with open(temp_file.name, 'rb') as f:
        pdf_content = f.read()

    # Delete the temporary file
    os.unlink(temp_file.name)

    # Return the PDF content with a response
    response = HttpResponse(pdf_content, content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="bill.pdf"'

    return response
'''
# using an other library without weasyprint
'''
def generate_bill_pdf(request, id):
    bill = Bill.objects.get(id=id)
    
    # Create HTML content for the bill
    template = get_template('restau/print_bill.html')
    context = {'bill':bill}  # Example data
    
    html_content = template.render(context)

    # Create a BytesIO buffer to write the PDF content
    pdf_buffer = BytesIO()

    # Generate PDF from HTML using xhtml2pdf
    pisa_status = pisa.CreatePDF(html_content, dest=pdf_buffer)

    # Serve the PDF content directly to the user's browser
    if not pisa_status.err:
        pdf_content = pdf_buffer.getvalue()
        pdf_buffer.close()

        # Return the PDF content with a response
        response = HttpResponse(pdf_content, content_type='application/pdf')
        response['Content-Disposition'] = 'inline; filename="bill.pdf"'  # Open PDF in the browser
        return response
    
    return HttpResponse('Failed to generate PDF: %s' % pisa_status.err)
    '''

# using reportlab library
from reportlab.lib.pagesizes import portrait
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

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

    content.append(Paragraph('<para align=center><strong>Eden - Restaurant</strong></para>', style_normal))
    content.append(Paragraph('<para align=center>Kigali - Rwanda</para>', style_normal))
    content.append(Paragraph('<para align=center>TIN: 122563662</para>', style_normal))
    content.append(Paragraph('<para align=center>TEL: +250787096960</para>', style_normal))
    content.append(Paragraph('<para align=center>------------------------------------------</para>', style_normal))
    content.append(Paragraph('<para align=center><strong>Bill</strong></para>', style_normal))
    content.append(Paragraph('<para align=center>Welcome Again ! </para>', style_normal))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Bill No:</strong> {bill.get_name()}', style_normal))
    content.append(Paragraph(f'<strong>Table No:</strong> {bill.table}', style_normal))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Cashier:</strong> {bill.compt}', style_normal))
    content.append(Paragraph(f'<strong>Date:</strong> {bill.created_at.date()}', style_normal))
    content.append(Spacer(1, 12))
    
    data = [['Item', 'Qty', 'Price', 'Value']]  # Header row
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
    content.append(Paragraph(f'<strong>Total: {bill.total_price()} rwf</strong>', styles['Heading2']))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Payment Type:</strong> {bill.payement_type}', style_normal))
    content.append(Spacer(1, 12))
    content.append(Paragraph('<para align=center>Thank you for your visit !</para>', style_normal))
    content.append(Paragraph('<para align=center>Have a nice day !</para>', style_normal))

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
        val = 'Paid'
    else:
        val = 'Not Paid'
        
    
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

    content.append(Paragraph('<para align=center><strong>Eden - Restaurant</strong></para>', style_heading))
    content.append(Paragraph('<para align=center>Kitchen Order Ticket</para>', style_heading))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Bill No:</strong> {bill.get_name_1()}', style_normal))
    content.append(Paragraph(f'<strong>Table No:</strong> {bill.table}', style_normal))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Agent:</strong> {bill.compt.get_id()}', style_normal))
    content.append(Paragraph(f'<strong>Date:</strong> {bill.created_at.date()}', style_normal))
    content.append(Spacer(1, 12))
    
    data = [['Item', 'Qty']]  # Header row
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