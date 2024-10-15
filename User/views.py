from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.core.mail import EmailMessage
from django.core.paginator import Paginator

from Manager.models import Bill
from User.models import Notification
from datetime import datetime

def cloturer_journee(request):
    aujourd_hui = datetime.today().date()
    
    notifications = Notification.objects.filter(created_at__date=aujourd_hui)
    factures = Bill.objects.filter(created_at__date=aujourd_hui)
    total_factures = factures.count()
    montant_total = sum(facture.total_price() for facture in factures)

    notifications_tries = {
        'success': notifications.filter(kind="success"),
        'warning': notifications.filter(kind="warning"),
        'error': notifications.filter(kind="error"),
        'info': notifications.filter(kind="info"),
    }

    sujet_email = 'Rapport journalier - Clôture de la journée'
    message_email = f"""
    Bonjour,

    Voici le rapport détaillé de la journée :

    ***Notifications***
    - Succès : {notifications_tries['success'].count()} notifications de type succès enregistrées aujourd'hui.
    - Avertissement : {notifications_tries['warning'].count()} notifications de type avertissement à surveiller.
    - Erreur : {notifications_tries['error'].count()} erreurs critiques à résoudre rapidement.
    - Info : {notifications_tries['info'].count()} informations diverses ont été notifiées.

    ***Statistiques sur les Factures***
    - Nombre total de factures générées aujourd'hui : {total_factures}.
    - Montant total encaissé : {montant_total} $.

    Nous avons connu une activité régulière aujourd'hui avec un flux important de transactions. Les notifications de succès indiquent des opérations réussies, cependant, nous devons prêter attention aux avertissements et aux erreurs pour améliorer nos processus.

    Si vous avez des questions concernant ce programme, n'hesitez pas à nous contacter. Ce message est automatique.

    Cordialement,
    Shop-G, 
    ***Code, Growth Alive***
    """
    
    email = EmailMessage(
        sujet_email, 
        message_email, 
        from_email='shop-g@codegrowthalive.com', 
        to=['biringaninedestin@gmail.com']
    )
    email.send()
    
    return HttpResponse("Rapport journalier envoyé avec succès !")

def historique(request):
    title = "Historique"
    nots_data = Notification.objects.all()
    paginator = Paginator(nots_data, 6)
    page_number = request.GET.get('page')
    nots = paginator.get_page(page_number)
    
    return render(request, 'user/historique.html', {'nots': nots, 'title': title})

def not_data(request, id):
    nots = Notification.objects.get(id=id)
    nots.read()
    return JsonResponse({'id': nots.id, 'kind': nots.kind, 'message': nots.message, 'created_at': nots.created_at})

