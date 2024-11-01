from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.utils.translation import gettext_lazy as _
from datetime import datetime, timedelta
from django.db.models import Count, Sum, F
from django.utils import timezone

from .models import Piece, Category
from .forms import PieceForm, CategoryForm
from User.models import Notification
from Manager.models import Bill

@login_required(login_url="login")
def home(request):
    try:
        today = timezone.now().date()
        this_year = today.year
        this_month = today.month

        if this_month == 1:
            last_month = 12
            last_month_year = this_year - 1
        else:
            last_month = this_month - 1
            last_month_year = this_year

        monthly_bills = Bill.objects.filter(created_at__year=this_year, created_at__month=this_month)
        last_month_bills = Bill.objects.filter(created_at__year=last_month_year, created_at__month=last_month)

        monthly_amount = monthly_bills.annotate(total_price=Sum(F('billrow_set__quantity') * F('billrow_set__unit_price'))).aggregate(Sum('total_price'))['total_price__sum'] or 0
        last_month_amount = last_month_bills.annotate(total_price=Sum(F('billrow_set__quantity') * F('billrow_set__unit_price'))).aggregate(Sum('total_price'))['total_price__sum'] or 0

        difference_percentage_amount = 0
        if last_month_amount > 0:
            difference_percentage_amount = ((monthly_amount - last_month_amount) / last_month_amount) * 100
        else:
            difference_percentage_amount = 100

        daily_bills = Bill.objects.filter(created_at__date=today)
        yesterday_bills = Bill.objects.filter(created_at__year=this_year, created_at__month=this_month, created_at__day=(today.day - 1))    

        daily_amount = daily_bills.annotate(total_price=Sum(F('billrow_set__quantity') * F('billrow_set__unit_price'))).aggregate(Sum('total_price'))['total_price__sum'] or 0
        yesterday_amount = yesterday_bills.annotate(total_price=Sum(F('billrow_set__quantity') * F('billrow_set__unit_price'))).aggregate(Sum('total_price'))['total_price__sum'] or 0

        daily_difference = 0
        if yesterday_amount > 0:
            daily_difference = ((daily_amount - yesterday_amount) / yesterday_amount) * 100
        else: 
            daily_difference = 100

        daily_bills_count = daily_bills.count()
        yesterday_bills_count = yesterday_bills.count()

        sign_bills = False
        if daily_bills_count > yesterday_bills_count:
            sign_bills = True

        stock_pieces = Piece.objects.all().count()


        return render(request, 'main/home.html', {
            'title': 'Accueil',
            'monthly_amount': monthly_amount,
            'difference_percentage_amount': difference_percentage_amount,
            'daily_amount': daily_amount,
            'daily_difference': daily_difference,
            'daily_bills_count': daily_bills_count,
            'sign_bills': sign_bills,
            'stock_pieces': stock_pieces,
            'daily_bills': daily_bills,
        })
    except:
        redirect('error')
 
@login_required(login_url="login")   
def dashboard_data(request):
    try:
        today = timezone.now().date()
        first_day_of_year = today.replace(month=1, day=1)
        last_week = today - timedelta(days=6)

        # Query data: total bills per day for the last 6 days + today
        bills = Bill.objects.filter(created_at__date__range=[last_week, today])
        days = [last_week + timedelta(days=i) for i in range(7)]  # Last 6 days + today

        bills_labels = [day.strftime("%Y-%m-%d") for day in days]
        bills_data = [bills.filter(created_at__date=day).count() for day in days]

        # Query data: total pieces per category
        categories = Category.objects.all()
        categories_labels = [cat.name for cat in categories]
        categories_data = [Piece.objects.filter(category=cat).count() for cat in categories]

        # Query data: total price per bill (calculated from BillRow)
        bills_total_price = []
        for day in days:
            total_price = Bill.objects.filter(created_at__date=day).annotate(
                total_price=Sum('billrow_set__unit_price')
            ).aggregate(total_day_price=Sum('total_price'))['total_day_price'] or 0
            bills_total_price.append(total_price)

        # Today's bills per payment type
        today_bills = Bill.objects.filter(created_at__date=today)
        payment_choices = dict(Bill._meta.get_field('payment_type').choices)  # Get payment choices
        today_bills_labels = list(payment_choices.values())  # ['Cash', 'Électronique', 'Impayée']
        today_bills_data = [today_bills.filter(payment_type=type).count() for type in payment_choices.keys()]

        # Bills per month for the current year
        monthly_bills = Bill.objects.filter(created_at__gte=first_day_of_year).values('created_at__month').annotate(count=Count('id')).order_by('created_at__month')
        months_labels = ['Janvier', 'Février', 'Mars', 'Avril', 'Mai', 'Juin', 'Juillet', 'Août', 'Septembre', 'Octobre', 'Novembre', 'Décembre']
        months_data = [monthly_bills.filter(created_at__month=month).first()['count'] if (monthly_bills.filter(created_at__month=month).exists()) else 0 for month in range(1, 13)]

        # Current month's bills per payment type (additional chart)
        current_month = today.month
        current_month_bills = Bill.objects.filter(created_at__month=current_month)
        month_bills_data = [current_month_bills.filter(payment_type=type).count() for type in payment_choices.keys()]

        return JsonResponse({
            'bills_labels': bills_labels,
            'bills_data': bills_data,
            'categories_labels': categories_labels,
            'categories_data': categories_data,
            'bills_total_price': bills_total_price,
            'today_bills_labels': today_bills_labels,
            'today_bills_data': today_bills_data,
            'months_labels': months_labels,  # Monthly chart labels
            'months_data': months_data,  # Monthly chart data
            'month_bills_labels': today_bills_labels,  # Same labels for the additional chart
            'month_bills_data': month_bills_data,  # Current month's bills per payment type
        })
    except:
        redirect('error')

@login_required(login_url="login")
# Category views
def category_list(request):
    title = 'Liste des catégories'
    categories = Category.objects.all()
    paginator = Paginator(categories, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'category_list.html', {'categories': page_obj, 'title': title})

@login_required(login_url="login")
def category_detail(request, id):
    try: 
        title = 'Catégorie'
        category = Category.objects.get(id=id)
        pieces = Piece.objects.filter(category=category)

        paginator = Paginator(pieces, 10)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        return render(request, 'stock/stock.html', {'category': category, 'title': title, 'pieces': page_obj})
    except:
        redirect('error')

@login_required(login_url="login")
def category_create(request):
    try:
        title = 'Ajouter une catégorie'
        form = CategoryForm(request.POST)
        try:
            if request.method == 'POST':
                if form.is_valid():
                    category = form.save()
                    Notification.objects.create(message=_(f"Une nouvelle catégorie: {category} a été créée."), kind="success")
                    return redirect('category_detail', id=category.id) 
            else:
                form = CategoryForm()
        except Exception as e:
            return render(request, 'category_form.html', {'form': form, 'error': e, 'title': title})

        return render(request, 'category_form.html', {'form': form, 'title': title})
    except:
        redirect('error')

@login_required(login_url="login")
def category_update(request, id):
    try:
        title = 'Modifier une catégorie'
        category = Category.objects.get(id=id)
        form = CategoryForm(request.POST, instance=category)
        try:
            if request.method == 'POST':
                if form.is_valid():
                    category = form.save()
                    Notification.objects.create(message=_(f"Cette catégorie: {category} a été modifiée."), kind="success")
                    return redirect('category_detail', id=category.id)
            else:
                form = CategoryForm(instance=category)
        except Exception as e:
            return render(request, 'category_form.html', {'form': form, 'error': e, 'title': title})

        return render(request, 'category_form.html', {'form': form, 'title': title})
    except:
        redirect('error')

@login_required(login_url="login")
def category_delete(request, id):
    try:
        category = Category.objects.get(id=id)
        Notification.objects.create(message=_(f"Cette catégorie: {category} a été effacée"), kind="error")
        category.delete()
        return redirect('category_list')
    except:
        redirect('error')

@login_required(login_url="login")
def piece_list(request):
    try:
        title = 'Liste des pièces'
        pieces = Piece.objects.all()
        categories = Category.objects.all()

        # Add pagination (10 pieces per page for example)
        paginator = Paginator(pieces, 10)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        return render(request, 'stock/stock.html', {'pieces': pieces, 'title': title, 'categories': categories})
    except:
        redirect('error')

@login_required(login_url="login")
def piece_cat(request, id):
    try:
        cat = Category.objects.get(id=id)
        title = f'Liste des pièces pour {cat}'
        pieces = Piece.objects.filter(category=cat)
        categories = Category.objects.all()

        paginator = Paginator(pieces, 10)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        return render(request, 'stock/stock.html', {'pieces': pieces, 'title': title, 'categories': categories, 'cat': cat})
    except:
        redirect('error')

@login_required(login_url="login")
def piece_detail(request, id):
    try:
        title = 'Détail'
        piece = Piece.objects.get(id=id)
        categories = Category.objects.all()
        form = PieceForm(instance=piece)
        return render(request, 'stock/stock.html', {'piece': piece, 'title': title, 'categories': categories, 'form':form})
    except:
        redirect('error')

@login_required(login_url="login")
@csrf_exempt
def piece_create(request):
    try:
        if request.method == 'POST':
            form = PieceForm(request.POST, request.FILES)
            if form.is_valid():
                piece = form.save()
                Notification.objects.create(message=_(f"Cet item: {piece} a été créé."), kind="success")

        return redirect('inventaire')
    except:
        redirect('error')

@login_required(login_url="login")
def piece_update(request, id):
    try:
        title = 'Modifier une pièce'
        piece = Piece.objects.get(id=id)
        form = PieceForm(request.POST, instance=piece)
        try:
            if request.method == 'POST':
                if form.is_valid():
                    piece = form.save()
                    Notification.objects.create(message=_(f"Cet item: {piece} a été modifié."), kind="success")
                    return redirect('piece_detail', id=piece.id)
            else:
                form = PieceForm(instance=piece)
        except Exception as e:
            return render(request, 'piece_form.html', {'form': form, 'error': e, 'title': title})

        return render(request, 'piece_form.html', {'form': form, 'title': title})
    except:
        redirect('error')

@login_required(login_url="login")
def piece_delete(request, id):
    try:
        piece = Piece.objects.get(id=id)
        Notification.objects.create(message=_(f"Cet item: {piece} a été effacé."), kind="error")
        piece.delete()
        return redirect('piece_list')
    except:
        redirect('error')

@login_required(login_url="login")
def add_stock(request, id):
    try:
        if request.method == 'POST':
            piece = get_object_or_404(Piece, id=id)
            qte = int(request.POST.get('qte', 0))  
            piece.add_stock(qte=qte)
            Notification.objects.create(message=_(f"La quantité en stock de {piece} a été ajoutée."), kind="info")  
            return redirect('piece_detail', id=id)
    except:
        redirect('error')

@login_required(login_url="login")
def remove_stock(request, id):
    try:
        piece = Piece.objects.get(id=id)
        piece.remove_stock()
        if piece.qte < 5:
            Notification.objects.create(message=_(f"La quantité en stock de {piece} est trop bas. Elle doit être augmentée."), kind="warning")
        return redirect('piece_detail', id=id)
    except:
        redirect('error')

@login_required(login_url="login")
def add_category_piece(request, id):
    try:
        piece = Piece.objects.get(id=id)
        try:
            category = Category.objects.get(id=request.POST['category'])
        except:
            category = None
        piece.add_category(category)
        Notification.objects.create(message=_(f"Cet item {piece} a été ajouté à cette catégorie: {category}"), kind="success") 
        return redirect('piece_detail', id=id)
    except:
        redirect('error')

@login_required(login_url="login")
def inventaire(request):
    title = 'Inventaire'
    pieces_data = Piece.objects.all()
    categories = Category.objects.all()
    # paginator_1 = Paginator(cats, 10)
    # page_number = request.GET.get('page')
    # categories = paginator_1.get_page(page_number)
    
    paginator_2 = Paginator(pieces_data, 10)
    page_number = request.GET.get('page')
    pieces = paginator_2.get_page(page_number)
    form_piece = PieceForm()
    form_category = CategoryForm() 
    return render(request, 'stock/stock.html', {'pieces': pieces_data, 'categories': categories, 'title': title, 'form_piece': form_piece, 'form_category': form_category})

def error(request):
    title = 'Erreur'
    return render(request, 'error/404.html', {'title': title})


def get_chart_data(request):
    # For example, retrieve bills from the past 7 days
    today = datetime.today().date()
    last_week = today - timedelta(days=7)
    
    # Query data: total bills per day
    bills = Bill.objects.filter(created_at__date__range=[last_week, today])
    days = [last_week + timedelta(days=i) for i in range(8)]  # Last 7 days plus today
    
    labels = [day.strftime("%Y-%m-%d") for day in days]
    data = [bills.filter(created_at__date=day).count() for day in days]

    # Return the data as JSON for Chart.js
    return JsonResponse({
        'labels': labels,
        'data': data,
    })

def chart_page(request):
    return render(request, 'main/chart.html')
