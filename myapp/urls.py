"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,include
from myapp import views
from .views import dashboard, student_result_view
from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
   
   path('dashboard/', views.dashboard, name='dashboard'),
   path('home/', views.home, name='home'),
   path('', dashboard, name='index_view'),
   path('student_dashboard/', views.student_dashboard, name='student_dashboard'),
   path('register/', views.register, name='register'),
   path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
   path('logout/', auth_views.LogoutView.as_view(), name='logout'),
   path('password-reset/',auth_views.PasswordResetView.as_view(template_name='password_reset.html'),name="password_reset",),
   path('password_reset/done/',auth_views.PasswordResetDoneView.as_view(template_name='password_reset_done.html'),name="password_reset_done",),
   path('password-reset-confirm/<uidb64>/<token>/',auth_views.PasswordResetConfirmView.as_view(template_name='password_reset_confirm.html'),name='password_reset_confirm',),
   path('password-reset-complete/',auth_views.PasswordResetCompleteView.as_view(template_name='spassword-reset-complete.html'),name='password_reset_complete'),
   path('semesters/', views.semesters, name='all_semester'),
   path('departments/', views.departments, name='departments'),
   path('academic_sessions/', views.academic_session, name='academic_sessions'),
   path('add_user/', views.add_user_view, name='add_user'),
   path('accounts/', views.account_list_view, name='all_accounts'),
   path('add-course/', views.course, name='course'),
   path('course-list/', views.course_list, name='course-list'),
   path('add-section/', views.section, name='section'),
   path('section-list/', views.section_list, name='section-list'),
   path('attendance/', views.daily_attendance, name='daily-attendance'),
   path('add-course-attendance/', views.course_attendance, name='course-attendance'),
   path('course-attendance-list/', views.course_attendance_list, name='course-attendance-list'),
   path('add-course-assign-to-teacher/', views.course_assign_to_teacher, name='add-course-assign-to-teacher'),
   path('course-assign-to-teacher-list/', views.course_assign_to_teacher_list, name='course-assign-to-teacher-list'),
   path('add-course-assign-to-student/', views.course_assign_to_student, name='add-course-assign-to-student'),
   path('course-assign-to-student-list/', views.course_assign_to_student_list, name='course-assign-to-student-list'),
   path('<int:student_id>/<int:semester>/', student_result_view, name='show_result'),
   path('details/<int:student_id>/<int:semester>/', views.show_result_by_semester, name='result_by_semester'),
   path('upload-subjects-csv/', views.upload_subjects_csv, name='import_subject_csv'),
   path('all_student/', views.students_view, name='all_student'),
   path('add_student/', views.add_student_view, name='add_student'),
   path('update_student/<int:pk>/', views.update_student_view, name='update_student'),
   path('<int:pk>/detail_student/', views.student_detail_view, name='student_details'),
   path('<int:pk>/delete_student/', views.student_delete_view, name='delete_student'),
   path('<int:pk>/students/', views.students_by_department_view, name='students_by_dept'),
   path('result/', views.student_result_view, name='result'),
   path('add_result_from_student/<int:pk>/', views.add_result_from_student_detail_view, name='add_result_in_details'),
   path('all_teacher/', views.teachers_view, name='all_teacher'),
   path('add_teacher/', views.add_teacher_view, name='add_teacher'),
   path('<int:pk>/details_teacher/', views.teacher_detail_view, name='teacher_details'),
   path('<int:pk>/update_teacher/', views.update_teacher_view, name='update_teacher'),
   path('<int:pk>/delete_teacher/', views.teacher_delete_view, name='delete_teacher'),
   path('designations/', views.designation_list_view, name='designations'),
   path('create/designation/', views.create_designation, name='create_designation'),
   path('subjects/', views.subject_set_view, name='subject_set'),
]
