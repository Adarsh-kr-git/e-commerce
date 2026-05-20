from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.utils.encoding import force_bytes

from orders.models import Order

from .forms import AddressForm, ProfileForm, RegisterForm


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False
            user.save()
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            verify_url = request.build_absolute_uri(reverse('verify_email', args=[uid, token]))
            send_mail(
                'Verify your UrbanCart account',
                f'Open this link to verify your account: {verify_url}',
                None,
                [user.email],
                fail_silently=True,
            )
            messages.success(request, 'Account created. Check the console email link to verify your account.')
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def verify_email(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save(update_fields=['is_active'])
        user.profile.email_verified = True
        user.profile.save(update_fields=['email_verified'])
        login(request, user)
        messages.success(request, 'Email verified successfully.')
        return redirect('account_dashboard')

    messages.error(request, 'Verification link is invalid or expired.')
    return redirect('register')


@login_required
def account_dashboard(request):
    orders = Order.objects.filter(user=request.user)[:5]
    return render(request, 'accounts/dashboard.html', {'orders': orders})


@login_required
def profile(request):
    request.user.profile
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user.profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user.profile, user=request.user)
    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def addresses(request):
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            address.save()
            messages.success(request, 'Address saved.')
            return redirect('addresses')
    else:
        form = AddressForm()
    return render(request, 'accounts/addresses.html', {'form': form, 'addresses': request.user.addresses.all()})

# Create your views here.
