from django.db import models

class Piece(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    update_at = models.DateTimeField(auto_now=True)
    name = models.CharField(max_length=200)
    description = models.TextField()
    qte = models.IntegerField()
    category = models.ForeignKey('Category', on_delete=models.CASCADE, related_name='pieces', blank=True, null=True)
    thumbnail = models.ImageField(upload_to='thumbnails/', blank=True, null=True)
    
    def __str__(self):
        return f'{self.category.name} - {self.name}'
    
    class Meta:
        ordering = ['-created_at']
    
    def add_stock(self, qte):
        self.qte += qte
        self.save()
        
    def remove_stock(self, qte):
        self.qte -= qte
        self.save()
        
    def add_category(self, category):
        self.category = category
        self.save()
    
class Category(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    update_at = models.DateTimeField(auto_now=True)
    name = models.CharField(max_length=200)
    description = models.TextField()
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Categories'
        
