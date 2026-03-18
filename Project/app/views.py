from django.shortcuts import render
from django.db.models import Q
from .models import Topic, Category, HowItWorksStep
from courses.models import Course

def home(request):
    """
    Home view with global search functionality.
    Filters topics and courses by keyword from GET request.
    """
    categories = Category.objects.all()
    topics = Topic.objects.all()
    courses = Course.objects.filter(is_active=True)
    how_it_works_steps = HowItWorksStep.objects.all()
    
    # Global Search: Filter by keyword if provided
    keyword = request.GET.get('keyword', '').strip()
    search_performed = False
    
    if keyword:
        search_performed = True
        # Search in topics: title and description
        topics = topics.filter(
            Q(title__icontains=keyword) | 
            Q(description__icontains=keyword)
        )
        
        # Search in courses: title, description, and teacher name
        courses = courses.filter(
            Q(title__icontains=keyword) | 
            Q(description__icontains=keyword) |
            Q(short_description__icontains=keyword) |
            Q(teacher__first_name__icontains=keyword) |
            Q(teacher__last_name__icontains=keyword)
        )
    
    context = {
        'categories': categories,
        'topics': topics,
        'courses': courses,
        'how_it_works_steps': how_it_works_steps,
        'keyword': keyword,
        'search_performed': search_performed,
    }
    return render(request, 'app/index.html', context)


