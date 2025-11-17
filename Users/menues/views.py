from django.contrib.auth.models import Permission
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.contrib.contenttypes.models import ContentType
from django.forms.models import model_to_dict
from django.contrib.auth.decorators import login_required,permission_required




from .models import Menues






def fetch_permitted_items(user, parent=None):
    if user.is_superuser:
        items = Menues.objects.filter(parent=parent)
    else:
        user_permissions = user.user_permissions.all()
        group_permissions = Permission.objects.filter(group__custom_user_set=user).distinct()

        # Collect content type ids from permissions before the union operation
        content_type_ids_user = user_permissions.values_list('content_type_id', flat=True).distinct()
        content_type_ids_group = group_permissions.values_list('content_type_id', flat=True).distinct()

        # Combine content type ids without using union()
        content_type_ids = content_type_ids_user | content_type_ids_group

        # Fetch all items that might be visible to the user
        potential_items = Menues.objects.filter(
            Q(parent=parent) & 
            (Q(content_type_id__in=content_type_ids) | 
             Q(content_type__isnull=True) | 
             Q(children__content_type_id__in=content_type_ids))
        ).distinct()

        # Filter out parent items that don't have at least one child the user can access, if they have children
        items = []
        for item in potential_items:
            if item.children.exists():  # Checks if there are children
                visible_children = item.children.filter(
                    Q(content_type_id__in=content_type_ids) | 
                    Q(content_type__isnull=True)
                )
                if visible_children.exists():
                    items.append(item)
            elif item.content_type_id is None or item.content_type_id in content_type_ids:
                items.append(item)

    result = []
    for item in items:
        children = fetch_permitted_items(user, parent=item)
        # Ensure that items are added to the result if they have visible children or are standalone items
        if children or item.content_type_id is not None or user.is_superuser:
            result.append({
                'item': item,
                'children': children
            })

    return result


def side_bar_context(request):
    """
    Context processor that provides sidebar items filtered by user permissions.
    """
    if not request.user.is_authenticated:
        return {'sidebar_items': []}

    sidebar_items = fetch_permitted_items(request.user)
    return {'sidebar_items': sidebar_items}















@login_required(login_url="user_login")
@permission_required('Users.view_menues',raise_exception=True)
def menue(request):
   parent_menus = Menues.objects.filter(parent__isnull=True)  # Assuming 'parent__isnull=True' identifies top-level menus
   return render(request, 'menues/index.html', {'parent_menus': parent_menus})



@login_required(login_url="user_login")
@permission_required('Users.view_menues',raise_exception=True)
def sidebar_items(request):
    """
    Returns JSON data required by DataTables for the sidebar items.
    Adds an optional filter for parent ID.
    """
    parent_id = request.GET.get('parent_id')  # Retrieve parent_id from query parameters, if present
    if parent_id:
        data = Menues.objects.filter(parent_id=parent_id).order_by('-created_at')
    else:
        data = Menues.objects.all().order_by('-created_at')

    menu_list = list(data.values(
        'id', 'title', 'icon_name', 'url', 'parent_id', 'parent_id__title',
        'order', 'content_type_id', 'content_type_id__model', 'created_at', 'updated_at'
    ))

    can_edit = request.user.has_perm('Users.change_menus')
    can_delete = request.user.has_perm('Users.delete_menus')

    # Send permission flags along with menu data
    response = {
        'data': menu_list,
        'can_edit': can_edit,
        'can_delete': can_delete
    }
    return JsonResponse(response, safe=False)




@login_required(login_url="user_login")
@permission_required('Users.add_menus',raise_exception=True)
def get_content_types(request):
    content_types = ContentType.objects.all().order_by('model')
    data = [{'id': ct.id, 'name': f"{ct.app_label}  .   {ct.model}"} for ct in content_types]
    return JsonResponse(data, safe=False)




@login_required(login_url="user_login")
@permission_required('Users.view_menus',raise_exception=True)
@require_POST
@csrf_exempt
def add_menue(request):
    # Mandatory fields check
    title = request.POST.get('title')
    icon_name = request.POST.get('icon_name')
    if not title or not icon_name:
        return JsonResponse({'status': 'error', 'message': 'Title and icon name are required.'}, status=400)

    # Optional fields
    url = request.POST.get('url', '')
    order = request.POST.get('order', 0)
    parent_id = request.POST.get('parent_id')

    # Handling parent_id if it's provided
    parent = None
    if parent_id:
        try:
            parent = Menues.objects.get(id=int(parent_id))
        except Menues.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Specified parent does not exist.'}, status=400)
        except ValueError:
            return JsonResponse({'status': 'error', 'message': 'Invalid parent ID.'}, status=400)

    # Create a new menu item
    new_menu = Menues(
        title=title,
        icon_name=icon_name,
        url=url,
        order=int(order) if str(order).isdigit() else 0,
        parent=parent
    )
    new_menu.save()

    return JsonResponse({
        'status': 'success',
        'menuId': new_menu.id,
        'message': 'New menu item created successfully.'
    })





@login_required(login_url="user_login")
@permission_required('Users.change_menus',raise_exception=True)
def edit_menu(request, id):
    menu = get_object_or_404(Menues, id=id)
    
    if request.method == 'GET':
        menu_data = model_to_dict(menu)
        # Assuming 'content_type' is a ForeignKey to ContentType
        menu_data['content_type'] = menu.content_type_id  # Just use the ID, or use a meaningful string
        return JsonResponse(menu_data)

    elif request.method == 'POST':
        data = request.POST
        menu.title = data.get('title')
        menu.icon_name = data.get('icon_name')
        menu.url = data.get('url')
        menu.parent_id = data.get('parent_id')

        # Update content type if needed, ensure you are handling the ID correctly
        content_type_id = data.get('content_type')
        if content_type_id:
            menu.content_type_id = content_type_id

        menu.order = data.get('order', 0)
        menu.save()
        return JsonResponse({'message': 'Menu updated successfully!'})
    



@login_required(login_url="user_login")
@permission_required('Users.delete_menus',raise_exception=True)
@csrf_exempt
def delete_menue(request, id):
    menu = get_object_or_404(Menues, id=id)
    menu.delete()
    return JsonResponse({'message': 'Menu deleted successfully!'})