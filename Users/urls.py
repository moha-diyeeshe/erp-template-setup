from django.urls import path
from . import views
from .users import views as users
from .menues import views as menu
from .roles import views as roles


urlpatterns = [
    path('',views.index,name='index'),
    path('forms/',views.form,name='forms'),
    path('form-items/',views.form_items,name='forms'),

    path('login/', views.user_login, name='user_login'),
    path('logout/', views.logout_view, name='logout'),
    path('change-password/', views.set_new_password, name='set_new_password'),







    path('menues/', menu.menue, name='menues'),
    path('menues/list/', menu.sidebar_items, name='sidebar_items'),
    path('content_types/', menu.get_content_types, name='get_content_types'),

    path('menues/add/', menu.add_menue, name='menu_create'),
    path('menues/edit/<int:id>/', menu.edit_menu, name='edit_menu'),
    path('menues/delete/<int:id>/', menu.delete_menue, name='deleete_menue'),









    path('users/', users.users, name='users'),
    path('users/list/', users.list_users, name='list_users'),
    path('add_user/', users.add_user, name='add_user'),
    path('edit_user/', users.edit_user, name='edit_user'),
    path('get_user/<int:user_id>/', users.get_user, name='get_user'),
    # path('users/add/', users.add_user, name='add_user'),
    # path('users/edit/<int:user_id>/', users.edit_user, name='edit_user'),
    path('users/delete/<int:user_id>/', users.delete_user, name='delete_user'),
    path('users/<int:user_id>/assignable-groups/', users.assignable_groups, name='assignable_groups'),
    path('users/<int:user_id>/removable-groups/', users.removable_groups, name='removable_groups'),
    path('users/<int:user_id>/assign-groups/', users.assign_groups, name='assign_groups'),
    path('users/<int:user_id>/remove-groups/', users.remove_groups, name='remove_groups'),
    path('users/<int:user_id>/assignable-permissions/', users.get_assignable_permissions, name='get_assignable_permissions'),
    path('users/<int:user_id>/removable-permissions/', users.get_removable_permissions, name='get_removable_permissions'),
    path('users/<int:user_id>/assign-permissions/', users.assign_permissions, name='assign_permissions'),
    path('users/<int:user_id>/remove-permissions/', users.remove_permissions, name='remove_permissions'),





    path('roles/',roles.groups,name='groups'),
    path('api/groups/', roles.manage_groups, name='manage-groups'),
    path('api/groups/<int:group_id>/', roles.manage_groups, name='manage-group-detail'),
    path('api/groups/<int:group_id>/', roles.manage_groups, name='manage-group-detail'),
    path('api/groups/<int:group_id>/permissions/', roles.permissions_by_group, name='permissions_by_group'),



   

]