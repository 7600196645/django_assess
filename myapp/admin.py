from django.contrib import admin
from .models import AcademicSession,Semester,Department,SemesterCombination

# Register your models here.
admin.site.register(AcademicSession)
admin.site.register(Semester)
admin.site.register(Department)
admin.site.register(SemesterCombination)
from django.contrib import admin
from .models import Course,Section,CourseAttendance,CourseAssignToTeacher,CourseAssignToStudent,DailyAttendance

# Register your models here.
admin.site.register(Course)
admin.site.register(Section)
admin.site.register(CourseAttendance)
admin.site.register(CourseAssignToTeacher)
admin.site.register(CourseAssignToStudent)
admin.site.register(DailyAttendance)

from django.contrib import admin
from . models import Result,Subject,SubjectCombination

# Register your models here.
admin.site.register(Result)
admin.site.register(Subject)
admin.site.register(SubjectCombination)

from django.contrib import admin
from . models import Student

# Register your models here.
admin.site.register(Student)

from django.contrib import admin
from . models import Teacher,Designation

# Register your models here.
admin.site.register(Designation)
admin.site.register(Teacher)