from django.contrib import admin
from .models import Category, Topic, Quiz, Assignment, HowItWorksStep


# Register your models here.


from django.contrib import admin
from .models import Category, Topic, Assignment, HowItWorksStep

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')

@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'category')

@admin.register(HowItWorksStep)
class HowItWorksStepAdmin(admin.ModelAdmin):
    list_display = ('order', 'title', 'icon_class')
    ordering = ('order',)

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'title')