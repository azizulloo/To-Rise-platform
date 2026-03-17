from django.db import models
from django.conf import settings

class Category(models.Model):
    name = models.CharField(max_length=100)
    icon_class = models.CharField(max_length=50, help_text="Masalan: bi-design")

    def __clstr__(self):
        return self.name

class Topic(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='topics')
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='topics/')
    count = models.IntegerField(default=0)

    def __str__(self):
        return self.title

# How It Works Steps
class HowItWorksStep(models.Model):
    order = models.PositiveIntegerField(unique=True, help_text="Tartib raqami")
    title = models.CharField(max_length=200)
    description = models.TextField()
    icon_class = models.CharField(max_length=50, help_text="Bootstrap icon classi, masalan: bi-search")

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"Step {self.order}: {self.title}"

# Test tizimi
class Quiz(models.Model):
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE)
    question = models.TextField()
    option1 = models.CharField(max_length=200)
    option2 = models.CharField(max_length=200)
    option3 = models.CharField(max_length=200)
    correct_answer = models.IntegerField(choices=[(1, '1-variant'), (2, '2-variant'), (3, '3-variant')])

# Vazifa topshirish
class Assignment(models.Model):
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='assignments/')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    submitted_at = models.DateTimeField(auto_now_add=True)