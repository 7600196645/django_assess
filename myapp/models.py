from django.db import models
from django.conf import settings
from model_utils.models import TimeStampedModel
from taggit.managers import TaggableManager


# Create your models here.

class Designation(TimeStampedModel):
    title = models.CharField(max_length=255)
    created = models.DateField(auto_now_add=True)

    def __str__(self):
        return str(self.title)



class Teacher(TimeStampedModel):
    name = models.CharField(max_length=150)
    photo = models.ImageField(upload_to='teachers',default='teacheravatar.jpg')
    date_of_birth = models.DateField(blank=True, null=True)
    designation = models.ForeignKey(Designation, on_delete=models.CASCADE)
    expertise = TaggableManager(blank=True)
    mobile = models.CharField(max_length=11, blank=True, null=True)
    email = models.CharField(max_length=255, blank=True, null=True)
    joining_date = models.DateField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.DO_NOTHING, null=True)

    class Meta:
        ordering = ['joining_date', 'name']

    def __str__(self):
        return '{} ({})'.format(self.name, self.designation)


class Department(TimeStampedModel):
    name = models.CharField(max_length=255, unique=True)
    code = models.PositiveIntegerField(blank=True, null=True)
    head = models.ForeignKey(Teacher, on_delete=models.CASCADE, blank=True, null=True)
    establish_date = models.DateField(auto_now_add=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.DO_NOTHING, null=True)

    def dept_code(self):
        if not self.code:
            return ""
        return self.code

    def __str__(self):
        return str(self.name)


class AcademicSession(TimeStampedModel):
    year = models.PositiveIntegerField(unique=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.DO_NOTHING, null=True)

    def __str__(self):
        return '{} - {}'.format(self.year, self.year + 1)


class Semester(TimeStampedModel):
    number = models.PositiveIntegerField(unique=True)
    guide = models.ForeignKey(Teacher, on_delete=models.CASCADE, default=None, null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.DO_NOTHING, null=True)

    class Meta:
        ordering = ['number', ]

    def __str__(self):
        if self.number == 1:
            return '1st'
        if self.number == 2:
            return '2nd'
        if self.number == 3:
            return '3rd'
        if 3 < self.number <= 12:
            return '%sth' % self.number


class SemesterCombination(TimeStampedModel):
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE)
    batch = models.ForeignKey(AcademicSession, on_delete=models.CASCADE)
    active = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.DO_NOTHING, null=True)

    class Meta:
        unique_together = ['department', 'semester']
        ordering = ['department', 'semester']

    def __str__(self):
        return '%s %s' % (self.semester, self.department)


class Course(TimeStampedModel):
    title = models.CharField(max_length=255)
    initial = models.CharField(max_length=255)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.DO_NOTHING, null=True)

    def __str__(self):
        return self.title


class Section(TimeStampedModel):
    name = models.CharField(max_length=255)
    course = models.ForeignKey(Course, on_delete=models.DO_NOTHING)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.DO_NOTHING, null=True)

    def __str__(self):
        return self.name

class Student(TimeStampedModel):
    name = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='students/',default='studentavar.png')
    date_of_birth = models.DateField(blank=True, null=True)
    roll = models.CharField(max_length=6, unique=True)
    registration_number = models.CharField(max_length=6, unique=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, default='1st')
    ac_session = models.ForeignKey(AcademicSession, on_delete=models.CASCADE, blank=True, null=True)
    mobile = models.CharField(max_length=11, blank=True, null=True)
    guardian_mobile = models.CharField(max_length=11, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.DO_NOTHING, null=True)

    def has_subjects(self):
        return SubjectCombination.objects.filter(semester=self.semester, department=self.department)

    def __str__(self):
        return '{} ({}) semester {} dept.'.format(self.name, self.semester, self.department)

    class Meta:
        ordering = ['semester', 'roll', 'registration_number']


class CourseAttendance(TimeStampedModel):
    date = models.DateTimeField(auto_now_add=True, blank=True)
    course = models.ManyToManyField(Course)
    teacher = models.ManyToManyField(Teacher)
    student = models.ManyToManyField(Student)

    def __int__(self):
        return self.id


class CourseAssignToTeacher(TimeStampedModel):
    course = models.ManyToManyField(Course)
    teacher = models.ManyToManyField(Teacher)
    assign_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.DO_NOTHING, null=True)

    def __int__(self):
        return self.id


class CourseAssignToStudent(TimeStampedModel):
    course = models.ManyToManyField(Course)
    student = models.ManyToManyField(Student)
    assigned_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.DO_NOTHING, null=True)

    def __int__(self):
        return self.id


class DailyAttendance(TimeStampedModel):
    student = models.ForeignKey(Student, on_delete=models.DO_NOTHING)
    teacher = models.ForeignKey(Teacher, on_delete=models.DO_NOTHING)
    is_present = models.BooleanField(default=False)
    date = models.DateField(auto_now_add=True)

class Subject(TimeStampedModel):
    name = models.CharField(max_length=50)
    subject_code = models.PositiveIntegerField(unique=True)
    instructor = models.ForeignKey(Teacher, on_delete=models.CASCADE,blank=True, null=True)
    theory_marks = models.PositiveIntegerField(blank=True, null=True)
    practical_marks = models.PositiveIntegerField(blank=True, null=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.DO_NOTHING, null=True)

    def __str__(self):
        return "{} ({})".format(self.name, self.subject_code)


class SubjectCombination(TimeStampedModel):
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE)
    subjects = models.ManyToManyField(Subject)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.DO_NOTHING, null=True)

    def __str__(self):
        return '{} {}'.format(self.department, self.semester)


class Result(TimeStampedModel):
    marks = models.PositiveIntegerField()
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE,blank=True, null=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE,blank=True, null=True)
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE,blank=True, null=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.DO_NOTHING, null=True)

    class Meta:
        unique_together = ['subject', 'student']

    def grade(self):
        if 80 <= self.marks <= 100:
            return 'A+'
        elif 60 <= self.marks < 80:
            return 'A'
        elif 50 <= self.marks < 60:
            return ' A-'
        elif 40 <= self.marks < 50:
            return 'B'
        else:
            return 'F'

    def __str__(self):
        return "{} {} in {}".format(self.student.name, self.grade(),self.subject.name)


