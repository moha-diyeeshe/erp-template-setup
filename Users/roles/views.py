from django.shortcuts import get_object_or_404, render
from django.contrib.auth.models import Group,Permission
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import json

from django.contrib.auth.decorators import login_required,permission_required





@login_required(login_url="user_login")
@permission_required('Users.role_manage_groups',raise_exception=True)
def groups(request):
    return render(request,'roles/index.html')





@login_required(login_url="user_login")
@permission_required('Users.role_manage_groups',raise_exception=True)
def manage_groups(request, group_id=None):
    try:
        data = json.loads(request.body) if request.body else {}
        name = data.get('name')

        if request.method == 'GET':
            if group_id:
                group = get_object_or_404(Group, pk=group_id)
                return JsonResponse({'id': group.id, 'name': group.name}, safe=False)
            else:
                groups = list(Group.objects.values('id', 'name'))
                return JsonResponse(groups, safe=False)

        elif request.method == 'POST':
            if not name:
                return JsonResponse({'error': 'Name field cannot be empty.'}, status=400)

            if group_id:
                group = get_object_or_404(Group, pk=group_id)
                group.name = name
                group.save()
                return JsonResponse({'message': 'Group updated successfully'}, status=200)
            else:
                group, created = Group.objects.get_or_create(name=name)
                if created:
                    return JsonResponse({'message': 'Group added successfully', 'id': group.id}, status=201)
                else:
                    return JsonResponse({'error': 'Group with this name already exists.'}, status=409)

        elif request.method == 'DELETE' and group_id:
            group = get_object_or_404(Group, pk=group_id)
            group.delete()
            return JsonResponse({'message': 'Group deleted successfully'}, status=200)

    
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request'}, status=400)












@login_required(login_url="user_login")
@permission_required('Users.role_manage_groups',raise_exception=True)
def permissions_by_group(request, group_id):
    group = get_object_or_404(Group, pk=group_id)

    if request.method == 'GET':
        all_permissions = Permission.objects.select_related('content_type').order_by('content_type__app_label', 'codename')
        grouped_permissions = {}

        for perm in all_permissions:
            ct = perm.content_type
            key = f"{ct.app_label} | {ct.model}"
            if key not in grouped_permissions:
                grouped_permissions[key] = []
            grouped_permissions[key].append({'id': perm.id, 'name': perm.name, 'codename': perm.codename})

        current_perms = list(group.permissions.values_list('id', flat=True))

        return JsonResponse({
            'permissions': grouped_permissions,
            'current_permissions': current_perms
        })

    elif request.method == 'POST':
        # Using request.POST to access FormData sent from the client

        print(request.POST)
        permission_ids = request.POST.getlist('permission_ids')
        action = request.POST.get('action')

        # Processing 'add' or 'remove' actions
        if action == 'add':
            permissions = Permission.objects.filter(id__in=permission_ids)
            group.permissions.add(*permissions)
        elif action == 'remove':
            permissions = Permission.objects.filter(id__in=permission_ids)
            group.permissions.remove(*permissions)

        return JsonResponse({'message': 'Permissions updated successfully'})

    return JsonResponse({'error': 'Method not allowed'}, status=405)