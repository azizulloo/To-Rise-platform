from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('course/<slug:slug>/', views.course_detail, name='course_detail'),
    path('course/<int:course_id>/enroll/', views.course_enroll, name='course_enroll'),
    path('course/<slug:slug>/students/', views.course_students, name='course_students'),
    path('lesson/<int:lesson_id>/', views.lesson_detail, name='lesson_detail'),
    path('student/<int:student_id>/progress/', views.student_progress, name='student_progress'),
    path('assignment/submit/', views.submit_assignment, name='submit_assignment'),
    path('learn/<slug:slug>/', views.learn_course, name='learn_course'),
    path('learn/<slug:slug>/lesson/<int:lesson_id>/', views.learn_course_lesson, name='learn_course_lesson'),
]
