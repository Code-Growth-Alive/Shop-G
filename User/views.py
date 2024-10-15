from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.core.mail import EmailMessage
from django.utils import timezone
from django.core.paginator import Paginator
from django.contrib.auth import get_user_model, login, logout, authenticate
from django.views.decorators.csrf import csrf_protect

from Manager.models import Bill
from User.models import Notification, User as Utilisateur
import random
import string

User = get_user_model()

def generate_password_code():
    numeric_part = ''.join(random.choices(string.digits, k=4))
    password_code = f"OWEN-{numeric_part}"
    return password_code

# Custom decorator to redirect logged-in users
def login_required_for_anonymous(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            # Redirect to home page if user is already logged in
            return redirect('home')
        else:
            # Call original view function if user is not logged in
            return view_func(request, *args, **kwargs)
    return wrapper

# Sign up view
def signup(request):
    error = ''
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get("password")
        username = request.POST.get("username")
        number = request.POST.get("number")
        try:
            user = User.objects.create_user(username=username, password=password, email=email, number=number)
            login(request, user)
            return redirect('home')
        except:
            error = "An error occurred"
    return render(request, 'user/signup.html', {'error': error})

# Logout view
def logout_user(request):
    logout(request)
    return redirect('login')

# Login view
@csrf_protect
@login_required_for_anonymous
def login_user(request):
    error = ''
    title = 'Login'
    if request.method == 'POST':
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            error = "Le nom d'utilisateur ou le mot de passe est incorrect. "
    return render(request, 'user/login.html', {'error': error, 'title': title})

# Profile view
def profile(request):
    title = 'Profile'
    user = request.user
    context = {'user': user, 'title': title}
    return render(request, 'user/user.html', context)

def profile_id(request, id):
    title = 'Profile'
    user = Utilisateur.objects.get(id=id)
    context = {'user': user, 'title': title}
    return render(request, 'user/user.html', context)

# Change password view
def change_password(request):
    error = ''
    title = 'Change Password'
    submitted = False
    if request.method == 'POST':
        user = request.user
        password = request.POST.get("old_password")
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")
        if confirm_password == new_password:
            if user.check_password(password):
                user.set_password(new_password)
                user.save()
                submitted = True
                return redirect('login')
            else:
                error = "Ce n'est pas votre mot de passe !"
        else:
            error = 'Utiliser le même mot de passe que le nouveau pour confirmer !'
            
    context = {'error': error, 'title': title, 'submitted':submitted}
    
    return redirect('profile')

# Forget password view
def forget_password(request):
    title = 'Forget Password'
    submitted = False
    error = ''
    
    if request.method == 'POST':
        email = request.POST.get("email")
        try:
            user = User.objects.get(email=email)
            new_password = generate_password_code()
            user.set_password(new_password)
            user.save()
            
            # Envoyer un email à l'utilisateur
            email_subject = 'Réinitialisation de votre mot de passe - Shop-G'
            email_html_message = f"""
            <html>
            <body style="font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px;">
              <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; padding: 30px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);">
                <table width="100%" cellpadding="0" cellspacing="0">
                  <tr>
                    <td style="text-align: center;">
                      <img src="https://via.placeholder.com/150x50?text=Shop-G+Logo" alt="Shop-G" style="height: 50px;">
                    </td>
                  </tr>
                  <tr>
                    <td>
                      <h2 style="color: #4A90E2; text-align: center; font-size: 24px;">Réinitialisation de mot de passe</h2>
                    </td>
                  </tr>
                  <tr>
                    <td>
                      <p style="font-size: 16px; color: #333333;">
                        Bonjour <strong>{user.username}</strong>,
                      </p>
                      <p style="font-size: 16px; color: #333333;">
                        Vous avez demandé à réinitialiser votre mot de passe. Voici votre nouveau mot de passe :
                      </p>
                      <p style="text-align: center; font-size: 18px; font-weight: bold; color: #ffffff; background-color: #4A90E2; padding: 10px; border-radius: 5px; display: inline-block;">
                        {new_password}
                      </p>
                      <p style="font-size: 16px; color: #333333;">
                        Nous vous recommandons de changer ce mot de passe après votre connexion pour renforcer la sécurité de votre compte.
                      </p>
                      <p style="font-size: 16px; color: #333333;">
                        Si vous n'avez pas fait cette demande, veuillez contacter notre support immédiatement.
                      </p>
                    </td>
                  </tr>
                  <tr>
                    <td style="text-align: center; padding-top: 20px;">
                      <p style="font-size: 16px; color: #333333;">Cordialement,</p>
                      <p style="font-size: 16px; color: #333333;"><strong>L'équipe Shop-G</strong></p>
                    </td>
                  </tr>
                  <tr>
                    <td style="text-align: center; padding-top: 30px;">
                      <p style="font-size: 12px; color: #999999;">© {timezone.now().year} Code, Growth Alive. Tous droits réservés.</p>
                    </td>
                  </tr>
                </table>
              </div>
            </body>
            </html>
            """

            # Send HTML email
            email = EmailMessage(
                email_subject,
                email_html_message,
                from_email='shop-g@codegrowthalive.com',
                to=[email]
            )
            email.content_subtype = 'html'  # Important to send HTML email
            email.send()
            
            submitted = True
            error = "Le nouveau mot de passe a été envoyé à votre adresse e-mail."
            return render(request, 'user/login.html', {'error': error, 'submitted': submitted, 'title': title})
        
        except User.DoesNotExist:
            error = "L'adresse e-mail que vous avez saisie n'existe pas dans notre système."

    context = {'error': error, 'title': title}
    return render(request, 'user/login.html', context)


# Edit profile view
# def edit_profile(request, id):
#    error = ''
#    title = 'Edit User'
#    user = User.objects.get(id=id)
#    if request.method == 'POST':
#        form = UserForm1(request.POST, instance=user)
#        if form.is_valid():
#            form.save()
#            return redirect('all_user')
#        else:
#            error = "There is some empty fields. "
#    else:
#        form = UserForm1(instance=user)
#    context = {
#        'form': form,
#        'error': error,
#        'title': title
#    }
#    return render(request, 'restau/create.html', context)

# All user view
def all_user(request):
    title = 'Users'
    users = Utilisateur.objects.all()
    context = {'users': users, 'title': title}
    return render(request, 'user/user.html', context)

@login_required
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.delete()
    return redirect('all_users')

def cloturer_journee(request):
    aujourd_hui = timezone.now().date()
    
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
    <html>
    <head>
      <style>
        body {{
            font-family: Arial, sans-serif;
            background-color: #ffffff;
            color: #000000;
            margin: 0;
            padding: 0;
        }}
        .container {{
            width: 100%;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f9f9f9;
            border: 1px solid #e0e0e0;
        }}
        .header {{
            background-color: #0044cc;
            color: #ffffff;
            padding: 10px;
            text-align: center;
        }}
        .content {{
            padding: 20px;
            background-color: #ffffff;
        }}
        .footer {{
            background-color: #0044cc;
            color: #ffffff;
            padding: 10px;
            text-align: center;
            font-size: 12px;
        }}
        h2 {{
            color: #0044cc;
        }}
        .section {{
            margin-bottom: 20px;
        }}
        .section-title {{
            font-weight: bold;
            margin-bottom: 10px;
        }}
        .stat {{
            padding: 10px;
            background-color: #f0f8ff;
            border: 1px solid #0044cc;
            margin-bottom: 10px;
        }}
      </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Rapport Journalier</h1>
                <p>Clôture de la journée - {aujourd_hui}</p>
            </div>
            <div class="content">
                <h2>Bonjour,</h2>
                <p>Voici le rapport détaillé de la journée :</p>

                <div class="section">
                    <div class="section-title">Notifications</div>
                    <div class="stat">
                        <strong>Succès :</strong> {notifications_tries['success'].count()} notifications de type succès enregistrées aujourd'hui.
                    </div>
                    <div class="stat">
                        <strong>Avertissements :</strong> {notifications_tries['warning'].count()} notifications de type avertissement à surveiller.
                    </div>
                    <div class="stat">
                        <strong>Erreurs :</strong> {notifications_tries['error'].count()} erreurs critiques à résoudre rapidement.
                    </div>
                    <div class="stat">
                        <strong>Infos :</strong> {notifications_tries['info'].count()} informations diverses ont été notifiées.
                    </div>
                </div>

                <div class="section">
                    <div class="section-title">Statistiques sur les Factures</div>
                    <div class="stat">
                        <strong>Nombre total de factures générées aujourd'hui :</strong> {total_factures}.
                    </div>
                    <div class="stat">
                        <strong>Montant total encaissé :</strong> {montant_total} $.
                    </div>
                </div>

                <p>
                    Nous avons connu une activité régulière aujourd'hui avec un flux important de transactions. Les notifications de succès indiquent des opérations réussies, cependant, nous devons prêter attention aux avertissements et aux erreurs pour améliorer nos processus.
                </p>

                <p>Si vous avez des questions concernant ce programme, n'hésitez pas à nous contacter. Ce message est automatique.</p>

                <p>Cordialement,</p>
                <p><strong>Shop-G</strong><br>Code, Growth Alive</p>
            </div>
            <div class="footer">
                <p>© {timezone.now().year} Code, Growth Alive. Tous droits réservés.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    email = EmailMessage(
        sujet_email, 
        message_email, 
        from_email='shop-g@codegrowthalive.com', 
        to=['biringaninedestin@gmail.com', 'elieamani2112004@gmail.com', 'akonkwaushindi@gmail.com', 'mahangobenedict4@gmail.com']
    )
    email.content_subtype = 'html'  # Set the email content as HTML
    email.send()
    
    logout(request=request)
    
    return redirect('home')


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

