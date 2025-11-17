from sqlite3 import IntegrityError
from django.http import JsonResponse
from .models import Users
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import permission_required,login_required
from django.views.decorators.csrf import csrf_exempt


from django.contrib import messages
from django.contrib.auth.models import Group,Permission
from django.views.decorators.http import require_http_methods
from django.core.exceptions import PermissionDenied,ObjectDoesNotExist


import re


def users(request):
    return render(request,'users/users.html')

def list_users(request):
    if request.user.is_superuser:
        users = Users.objects.all()
    else:
        users = Users.objects.filter(is_superuser=False)  # Exclude superuser from the list for non-superusers

    # Add permissions to the user data
    users_data = []
    for user in users:
        user_data = {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'is_active': user.is_active,
            'is_staff': user.is_staff,
            'can_edit': request.user.has_perm('Users.change_users'),
            'can_delete': request.user.has_perm('Users.delete_users'),
            'can_assign_groups': request.user.has_perm('Users.assign_user_to_groups'),
            'can_remove_groups': request.user.has_perm('Users.remove_user_to_groups'),
            'can_assign_permissions': request.user.has_perm('auth.change_permission'),
            'can_remove_permissions': request.user.has_perm('auth.delete_permission'),
        }
        users_data.append(user_data)

    if request.htmx:
        print("HTMX request received")
        return render(request, 'users/partials/user_table_body.html', {'users_data': users_data})
    else:
        print("no htmx request found ")

    return JsonResponse(users_data, safe=False)









# @login_required(login_url="user_login")
# @permission_required('Users.add_users', raise_exception=True)
# @require_POST
# def add_user(request):
#     try:
#         username = request.POST.get('username').strip()
#         email = request.POST.get('email').strip()
#         first_name = request.POST.get('first_name', '').strip()
#         last_name = request.POST.get('last_name', '').strip()
#         is_active = request.POST.get('is_active', 'false').lower() == 'true'

#         if not username:
#             return JsonResponse({'error': 'Username is required'}, status=400)
#         if Users.objects.filter(username=username).exists():
#             return JsonResponse({'error': 'Username already exists'}, status=409)

#         if not email or not re.match(r"[^@]+@[^@]+\.[^@]+", email):
#             return JsonResponse({'error': 'Invalid email'}, status=400)
#         if Users.objects.filter(email=email).exists():
#             return JsonResponse({'error': 'Email already in use'}, status=409)

#         user = Users.objects.create(
#             username=username,
#             email=email,
#             first_name=first_name,
#             last_name=last_name,
#             is_active=is_active,
#             user_must_change_password=True,
#         )
#         user.set_password('Beco123')  # Set a default or generated password
#         user.save()

#         if request.htmx:
#             # Returning a partial HTML update to the user list section
#             return render(request, 'users/user_list_partial.html', {'users_data': [user_data]})

#         return JsonResponse({'message': f'{request.user.username} created successfully {user.first_name} {user.last_name}', 'id': user.id}, status=201)
#     except Exception as e:
#         return JsonResponse({'error': str(e)}, status=500)




@csrf_exempt
def delete_user(request, user_id):
    try:
        user = Users.objects.get(pk=user_id)
        if request.method == 'POST':

            user.delete()
            return JsonResponse({'message': 'User deleted successfully'}, status=204)
        else:
            return JsonResponse({'message': 'invalid http method'}, status=400)
    except user.DoesNotExist:
        return JsonResponse({'error': 'User not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
    







# @login_required(login_url="user_login")
# @permission_required('Users.change_users', raise_exception=True)
# def edit_user(request, user_id):
#     try:
#         user = Users.objects.get(pk=user_id)
#         if request.method == 'GET':
#             # Handle GET request: return user's data
#             user_data = {
#                 'id': user.id,
#                 'email': user.email,
#                 'username': user.username,
#                 'first_name': user.first_name,
#                 'last_name': user.last_name,
#                 'is_active': user.is_active,
#                 'is_staff': user.is_staff,
#             }
#             return JsonResponse(user_data, status=200)
        
#         elif request.method == 'POST':
#             email = request.POST.get('email').strip()

#             if not email or not re.match(r"[^@]+@[^@]+\.[^@]+", email):
#                 return JsonResponse({'error': 'Invalid email'}, status=400)
#             if Users.objects.exclude(pk=user_id).filter(email=email).exists():
#                 return JsonResponse({'error': 'Email already in use'}, status=409)

#             user.email = email
#             user.username = request.POST.get('username', user.username).strip()
#             user.first_name = request.POST.get('first_name', user.first_name).strip()
#             user.last_name = request.POST.get('last_name', user.last_name).strip()
#             user.is_active = request.POST.get('is_active', 'false').lower() == 'true'
#             user.is_staff = request.POST.get('is_staff', 'false').lower() == 'true'
#             user.save()

#             if request.htmx:
#                 # Returning updated user data after edit
#                 return render(request, 'users/user_list_partial.html', {'users_data': [user]})

#             return JsonResponse({'message': 'User updated successfully'}, status=200)
#     except Users.DoesNotExist:
#         return JsonResponse({'error': 'User not found'}, status=404)
#     except Exception as e:
#         return JsonResponse({'error': str(e)}, status=400)





# Helper function to validate the user data manually
def validate_user_data(data):
    errors = []
    if not data.get('email'):
        errors.append('Email is required.')
    if not data.get('username'):
        errors.append('Username is required.')
    if len(data.get('first_name', '')) == 0:
        errors.append('First name is required.')
    if len(data.get('last_name', '')) == 0:
        errors.append('Last name is required.')
    return errors

# View for adding a new user
def add_user(request):
    if request.method == "POST":
        # Get the data from the request
        data = {
            'email': request.POST.get('email'),
            'username': request.POST.get('username'),
            'first_name': request.POST.get('first_name'),
            'last_name': request.POST.get('last_name'),
            'is_active': request.POST.get('is_active') == 'true'  # Convert string to boolean
        }

        # Validate the data
        errors = validate_user_data(data)
        if errors:
            return JsonResponse({'errors': errors}, status=400)

        try:
            # Create and save the new user
            user = Users.objects.create(
                email=data['email'],
                username=data['username'],
                first_name=data['first_name'],
                last_name=data['last_name'],
                is_active=data['is_active']
            )
            # Return the updated list of users
            users = Users.objects.all()
            return render(request, 'users/users.html', {'users_data': users})
        except IntegrityError:
            return JsonResponse({'error': 'User with this email or username already exists.'}, status=400)

    return JsonResponse({'error': 'Invalid request method.'}, status=400)


# View for editing an existing user
def edit_user(request):
    if request.method == "POST":
        # Get the user id and fetch the user object
        user_id = request.POST.get('userId')
        user = get_object_or_404(Users, id=user_id)

        # Get the data from the request
        data = {
            'email': request.POST.get('email'),
            'username': request.POST.get('username'),
            'first_name': request.POST.get('first_name'),
            'last_name': request.POST.get('last_name'),
            'is_active': request.POST.get('is_active') == 'true'  # Convert string to boolean
        }

        # Validate the data
        errors = validate_user_data(data)
        if errors:
            return JsonResponse({'errors': errors}, status=400)

        try:
            # Update the user object
            user.email = data['email']
            user.username = data['username']
            user.first_name = data['first_name']
            user.last_name = data['last_name']
            user.is_active = data['is_active']
            user.save()
            messages.success(request,'user f"{user.username} successfully updated.')
            # Return the updated list of users
            users = Users.objects.all()
            return render(request, 'users/users.html', {'users': users})
        except IntegrityError:
            return JsonResponse({'error': 'User with this email or username already exists.'}, status=400)

    return JsonResponse({'error': 'Invalid request method.'}, status=400)


# View to get the user data for editing
def get_user(request, user_id):
    user = get_object_or_404(Users, id=user_id)
    return render(request, 'users/partials/user_edit_partial.html', {'user': user})














@login_required(login_url="user_login")
@permission_required('Users.assign_user_to_groups',raise_exception=True)
def assignable_groups(request, user_id):
 

    user = Users.objects.get(pk=user_id)
    # Fetch groups not currently assigned to the user
    current_groups = user.groups.values_list('id', flat=True)
    assignable_groups = Group.objects.exclude(id__in=current_groups)

    groups_data = [{'id': group.id, 'name': group.name} for group in assignable_groups]
    return JsonResponse({'groups': groups_data})














@login_required(login_url="user_login")
@permission_required('Users.remove_user_to_groups',raise_exception=True)
def removable_groups(request, user_id):
    if not request.user.has_perm('System_settings.Users.change_users'):
        raise PermissionDenied

    user = Users.objects.get(pk=user_id)
    removable_groups = user.groups.all()

    groups_data = [{'id': group.id, 'name': group.name} for group in removable_groups]
    return JsonResponse({'groups': groups_data})












@login_required(login_url="user_login")
@permission_required('Users.assign_user_to_groups',raise_exception=True)
def assign_groups(request, user_id):
    try:
        user = Users.objects.get(pk=user_id)
        group_ids = request.POST.getlist('groups[]')
        groups = Group.objects.filter(id__in=group_ids)
        user.groups.add(*groups)  # Add new groups to existing ones
        return JsonResponse({'status': 'success', 'message': f'{user.email} groups updated successfully.'})
    except Users.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'User not found'}, status=404)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    





@login_required(login_url="user_login")
@permission_required('Users.remove_user_to_groups',raise_exception=True)
@require_POST
def remove_groups(request, user_id):
    if not request.user.has_perm('System_settings.Users.change_user'):
        raise PermissionDenied

    user = Users.objects.get(pk=user_id)
    group_ids = request.POST.getlist('groups[]')  # Adjusted to correctly fetch the data
    print("Group IDs to Remove:", group_ids)  # Should now show ['1']

    groups = Group.objects.filter(id__in=group_ids)
    print("Groups Retrieved:", groups)  # Should now show the correct groups if IDs are valid

    user.groups.remove(*groups)
    user.save()

    return JsonResponse({'message': 'Groups removed successfully.'}, status=200)












@login_required(login_url="user_login")
@permission_required('auth.change_permission',raise_exception=True)
def get_assignable_permissions(request, user_id):
    # Fetch permissions that could potentially be assigned to the user
    user = Users.objects.get(id=user_id)
    if user.is_superuser:
        return JsonResponse({'message': 'super user can not be assign Permissions '})
    all_permissions = Permission.objects.all().order_by()  # Clearing any default ordering
    user_permissions = user.user_permissions.all().order_by()  # Clearing any default ordering
    assignable_permissions = all_permissions.difference(user_permissions)
    
    data = [{'id': perm.id, 'name': perm.name} for perm in assignable_permissions]
    return JsonResponse({'permissions': data})














@login_required(login_url="user_login")
@permission_required('auth.delete_permission',raise_exception=True)
@require_http_methods(["GET"])
def get_removable_permissions(request, user_id):
    user = Users.objects.get(id=user_id)
    # Fetch permissions currently assigned to the user

    if user.is_superuser:
        return JsonResponse({'message': 'super user can not be assign Permissions '})

    removable_permissions = user.user_permissions.all().order_by()  # Clearing any default ordering
    
    data = [{'id': perm.id, 'name': perm.name} for perm in removable_permissions]
    return JsonResponse({'permissions': data})









@login_required(login_url="user_login")
@permission_required('auth.change_permission',raise_exception=True)
@require_http_methods(["POST"])
def assign_permissions(request, user_id):
    # Assign selected permissions to the user
    user = Users.objects.get(id=user_id)
    permissions = request.POST.getlist('permissions')
    permissions_objs = Permission.objects.filter(id__in=permissions)
    user.user_permissions.add(*permissions_objs)
    return JsonResponse({'message': 'Permissions assigned successfully.'})







@login_required(login_url="user_login")
@permission_required('Users.auth.delete_permission',raise_exception=True)
@require_http_methods(["POST"])
def remove_permissions(request, user_id):
    # Remove selected permissions from the user
    user = Users.objects.get(id=user_id)
    permissions = request.POST.getlist('permissions')
    permissions_objs = Permission.objects.filter(id__in=permissions)
    user.user_permissions.remove(*permissions_objs)
    return JsonResponse({'message': 'Permissions removed successfully.'})