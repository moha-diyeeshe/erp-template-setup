from django.contrib.contenttypes.models import ContentType
from django.db import models

class Menues(models.Model):
    title = models.CharField(max_length=200)
    icon_name = models.CharField(max_length=200)
    url = models.CharField(max_length=200, blank=True, null=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    order = models.IntegerField(default=0)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True, blank=True, related_name='sidebar_items')
    created_at = models.DateTimeField(auto_now_add=True,null=True,blank=True)
    updated_at = models.DateTimeField(auto_now=True,blank=True,null=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title

  
