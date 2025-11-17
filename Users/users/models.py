from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission







# Create your models here.
class Users(AbstractUser):
    """groups and permissions explictly declared becouse they make errors in my code unless i declared 
     it cause below error
       Users.Users.groups: (fields.E304) Reverse accessor 'Group.user_set' for 'Users.Users.groups' clashes with reverse accessor for 'auth.User.groups'.
        HINT: Add or change a related_name argument to the definition for 'Users.Users.groups' or 'auth.User.groups'.
            """


    user_must_change_password = models.BooleanField(default=False)
    modified_date = models.DateTimeField(auto_now=True)
    groups = models.ManyToManyField(
        Group, 
        related_name='custom_user_set', 
        blank=True
    )
    user_permissions = models.ManyToManyField(
        Permission, 
        related_name='custom_user_permissions_set', 
        blank=True
    )

    class Meta:
        db_table = 'users'  # Custom table name
        ordering = ['-username']  # Orders users by username in descending order
        permissions = [
            ('assign_user_to_groups', 'Can assign user to groups'),
            ('remove_user_to_groups', 'Can remove user from groups'),
            ('role_manage_groups', 'Can manage Groups groups'),
        ]


    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __str__(self):
        return self.username  