from django.contrib.auth.models import User
from django.db import models

class Task(models.Model):
    CATEGORY_CHOICES = [
        ('general', 'General'),
        ('work', 'Work'),
        ('study', 'Study'),
        ('health', 'Health'),
        ('personal', 'Personal'),
        ('sport', 'Sport'),
        ('cycling', 'Cycling'),
        ('running', 'Running'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='general')
    date = models.DateField()
    time = models.TimeField()
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['completed', 'date', 'time', 'created_at']

    def __str__(self):
        return self.title

    @property
    def category_image_url(self):
        images = {
            'general': 'https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&w=900&q=80',
            'work': 'https://images.unsplash.com/photo-1497366754035-f200968a6e72?auto=format&fit=crop&w=900&q=80',
            'study': 'https://images.unsplash.com/photo-1513258496099-48168024aec0?auto=format&fit=crop&w=900&q=80',
            'health': 'https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=900&q=80',
            'personal': 'https://images.unsplash.com/photo-1497215728101-856f4ea42174?auto=format&fit=crop&w=900&q=80',
            'sport': 'https://images.unsplash.com/photo-1461896836934-ffe607ba8211?auto=format&fit=crop&w=900&q=80',
            'cycling': 'https://images.unsplash.com/photo-1541625602330-2277a4c46182?auto=format&fit=crop&w=900&q=80',
            'running': 'https://images.unsplash.com/photo-1476480862126-209bfaa8edc8?auto=format&fit=crop&w=900&q=80',
        }
        return images.get(self.category, images['general'])

    @property
    def category_icon_class(self):
        icons = {
            'general': 'bi-list-check',
            'work': 'bi-briefcase',
            'study': 'bi-book',
            'health': 'bi-heart-pulse',
            'personal': 'bi-person-heart',
            'sport': 'bi-trophy',
            'cycling': 'bi-bicycle',
            'running': 'bi-lightning-charge',
        }
        return icons.get(self.category, icons['general'])
