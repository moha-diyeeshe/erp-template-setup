from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import SetPasswordForm

from django.contrib.auth import authenticate, login,logout
from django.contrib import messages
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt


# Create your views here.


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_active:
                login(request, user)
                if user.user_must_change_password:
                    return redirect('set_new_password')  # Redirects user to set new password page
                else:
                    return redirect('index')  # Redirects to dashboard or another page if no password change needed
            else:
                return render(request, 'login.html',)
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})

    return render(request, 'login.html')














@login_required(login_url="user_login")
def logout_view(request):
    logout(request)
    return redirect('user_login')
    



@login_required
def set_new_password(request):
    if request.method == 'POST':
        form = SetPasswordForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Keeps the user logged in after changing their password
            user.user_must_change_password = False  # Assuming this flag exists on your user model
            user.save()
            return JsonResponse({'status': 'success', 'message': 'Password updated successfully!'}, status=200)
        else:
            messages.warning(request,'invalid username or password ')
            errors = {field: error[0] for field, error in form.errors.items()}
            return JsonResponse({'status': 'error', 'errors': errors}, status=400)
    else:
        # If it's a GET request, we render the password change form
        form = SetPasswordForm(request.user)
        return render(request, 'layout/user_must_change_password.html', {'form': form})
    





def index(request):
    return render(request,'base.html')

def form(request):
    return render(request,'layout/forms/form.html')

def form_items(request):
    return render(request,'layout/forms/forms-items.html')