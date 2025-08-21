from django.shortcuts import render,redirect, get_object_or_404
from django.http import HttpResponse,HttpResponseForbidden
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User,Group
from .models import Student, Teacher, Semester, Department, AcademicSession, Section, Course, CourseAttendance, CourseAssignToTeacher, CourseAssignToStudent, DailyAttendance, Result, Subject,SemesterCombination, Designation
from .forms import UserRegistrationForm, SemesterForm, DepartmentForm, AcademicSessionForm, SectionForm, CourseForm, CourseAttendanceForm, CourseAssignToTeacherForm, CourseAssignToStudentForm, StudentForm, TeacherForm, TeacherDesignationForm,SubjectForm
from django.contrib.auth.decorators import login_required, user_passes_test
from rolepermissions.roles import assign_role
from django.forms import modelformset_factory
import csv, io
from django.db import IntegrityError
from django.views.decorators.csrf import csrf_exempt



# Create your views here.
def user_is_staff(user):        
      return user.is_staff  #return true if user is staff member

def is_staff_or_admin(user):
    return user.is_staff or user.is_superuser

@csrf_exempt
@user_passes_test(is_staff_or_admin, login_url='login')               #built-in decorator user pass in test that only access this fun otherwise it will redirect to login 
def dashboard(request):
    total_students = Student.objects.count()
    total_teachers = Teacher.objects.count()
    context = {
        'total_students': total_students,
        'total_teachers': total_teachers,
    }
    return render(request, 'dashboard.html', context)

@login_required(login_url='login')
def student_dashboard(request):
    # Get the student linked to the logged-in user
    student = get_object_or_404(Student, username=request.user.username)

    context = {
        'student': student
    }
    return render(request, 'student_dashboard.html', context)


@csrf_exempt
def register(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        if user_form.is_valid():
            new_user = user_form.save(commit=False)
            new_user.set_password(user_form.cleaned_data['password'])

            # Set staff/admin  role based on form input
            is_staff = user_form.cleaned_data.get('is_staff', False)
            is_superuser = user_form.cleaned_data.get('is_superuser', False)
            is_student = user_form.cleaned_data.get('is_student', False)

            new_user.is_superuser = is_superuser or is_staff
            new_user.is_staff = is_staff
            new_user.is_student = is_student
            new_user.save()

            if is_student:
                student_group, created = Group.objects.get_or_create(name='student')
                new_user.groups.add(student_group)


            auth_user = authenticate(username=user_form.cleaned_data['username'],
                                     password=user_form.cleaned_data['password'])
            if auth_user is not None:
                login(request, auth_user)

                if auth_user.is_staff or auth_user.is_superuser:
                    return redirect('dashboard')
                
                elif auth_user.groups.filter(name='student').exists():
                    return redirect('student_dashboard')  # make sure this URL exists
                
                else:
                    return redirect('home')
            else:
                return render(request, 'register.html', {'user_form': user_form,'error': 'Authentication failed. Please try logging in manually.'})

        else:
         return render(request, 'register.html', {'user_form': user_form})
    else:
        user_form = UserRegistrationForm()
    return render(request, 'register.html', {'user_form': user_form})

def is_staff_user(user):
    return user.is_staff

@login_required(login_url='login')
@user_passes_test(is_staff_user, login_url='home')
def account_list_view(request):
    users = User.objects.all()
    context = {'myapp': users}
    return render(request, 'accounts_list.html', context)

def user_is_staff(user):
    return user.is_staff

@login_required
def add_user_view(request):
    if request.user.has_perm('create_stuff'):
        if request.method == 'POST':
            user_form = UserRegistrationForm(request.POST)
            if user_form.is_valid():
                role = request.POST.get('user_role')
                if role == 'admin':
                    user = user_form.save()
                    assign_role(user, 'admin')
                    return redirect('all_accounts')
                elif role == 'stuff':
                    user = user_form.save()
                    assign_role(user, 'stuff')
                    return redirect('all_accounts')
            else:
                return render(request, 'add_user.html')
        else:
            user_form = UserRegistrationForm()
        context = {
            'user_form': user_form,
        }
        return render(request, 'add_user.html', context)
    else:
        return render(request, 'permission_required.html')


@user_passes_test(user_is_staff)
def semesters(request):
    '''
    Shows semester list and 
    contains semester create form
    '''
    all_sems = Semester.objects.all()
    if request.method == 'POST':
        form = SemesterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('all_semester')
    form = SemesterForm()
    ctx = {
        'all_sems': all_sems,
        'form': form,
    }
    return render(request, 'all_semester.html', ctx)


@user_passes_test(user_is_staff)
def academic_session(request):
    '''
    Responsible for academic session list view
    and academic session create view.
    '''
    if request.method == 'POST':
        form = AcademicSessionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('academic_sessions')
    else:
        form = AcademicSessionForm()
    all_academic_session = AcademicSession.objects.all()
    ctx = {
        'form': form,
        'academic_sessions': all_academic_session,
    }
    return render(request, 'academic_sessions.html', ctx)


@user_passes_test(user_is_staff)
def departments(request):
    '''
    Responsible for department list view
    and department create view.
    '''
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('departments')
    else:
        form = DepartmentForm()
    all_department = Department.objects.all()
    ctx = {
        'form': form,
        'departments': all_department,
    }
    return render(request, 'departments.html', ctx)


@user_passes_test(user_is_staff)
def delete_semester(request, pk):
    pass


@user_passes_test(user_is_staff)
def course(request):
    """
    Create course here
    """
    if request.method == 'POST':
        course_form = CourseForm(request.POST)
        if course_form.is_valid():
            course_form.save()
    form = CourseForm()
    context = {
        "form": form
    }
    return render(request, 'add_course.html', context)


@user_passes_test(user_is_staff)
def course_list(request):
    """
    Course list is here
    """
    if request.method == 'GET':
        all_course = Course.objects.all()
        context = {
            "all_course": all_course
        }
        return render(request, 'course_list.html', context)


@user_passes_test(user_is_staff)
def section(request):
    """
    Create section here
    """
    if request.method == 'POST':
        section_form = SectionForm(request.POST)
        if section_form.is_valid():
            section_form.save()
    form = SectionForm()
    context = {
        "form": form
    }
    return render(request, 'add_section.html', context)


@user_passes_test(user_is_staff)
def section_list(request):
    """
    Section list is here
    """
    if request.method == 'GET':
        all_section = Section.objects.all()
        context = {
            "all_section": all_section
        }
        return render(request, 'section_list.html', context)


@user_passes_test(user_is_staff)
def course_attendance(request):
    """
    Create course attendance here
    """
    if request.method == 'POST':
        course_attendance_form = CourseAttendanceForm(request.POST)
        if course_attendance_form.is_valid():
            course_attendance_form.save()
    form = CourseAttendanceForm()
    context = {
        "form": form
    }
    return render(request, 'add_course_attendance.html', context)


@user_passes_test(user_is_staff)
def course_attendance_list(request):
    """
    Course attendance list is here
    """
    if request.method == 'GET':
        all_course_attendance = CourseAttendance.objects.all()
        context = {
            "all_course_attendance": all_course_attendance
        }
        return render(request, 'course_attendance_list.html', context)


@user_passes_test(user_is_staff)
def course_assign_to_teacher(request):
    """
    Course assign to teacher form here
    """
    if request.method == 'POST':
        course_assign_to_teacher_form = CourseAssignToTeacherForm(request.POST)
        if course_assign_to_teacher_form.is_valid():
            course_assign_to_teacher_form.save()
    form = CourseAssignToTeacherForm()
    context = {
        "form": form
    }
    return render(request, 'add_course_assign_to_teacher.html', context)


@user_passes_test(user_is_staff)
def course_assign_to_teacher_list(request):
    """
    Course assign to teacher list is here
    """
    if request.method == 'GET':
        all_course_assign_to_teacher = CourseAssignToTeacher.objects.all()
        context = {
            "all_course_assign_to_teacher": all_course_assign_to_teacher
        }
        return render(request, 'course_assign_to_teacher_list.html', context)


@user_passes_test(user_is_staff)
def course_assign_to_student(request):
    """
    Course assign to student form here
    """
    if request.method == 'POST':
        course_assign_to_student_form = CourseAssignToStudentForm(request.POST)
        if course_assign_to_student_form.is_valid():
            course_assign_to_student_form.save()
    form = CourseAssignToStudentForm()
    context = {
        "form": form
    }
    return render(request, 'add_course_assign_to_student.html', context)


@user_passes_test(user_is_staff)
def course_assign_to_student_list(request):
    """
    Course assign to student list is here
    """
    if request.method == 'GET':
        all_course_assign_to_student = CourseAssignToStudent.objects.all()
        context = {
            "all_course_assign_to_student": all_course_assign_to_student
        }
        return render(request, 'course_assign_to_student_list.html', context)


@user_passes_test(user_is_staff)
def daily_attendance(request):
    formset = modelformset_factory(DailyAttendance, fields=('__all__'))
    sem = Semester.objects.get(id=1)
    dept = Department.objects.get(id=1)
    if request.method == 'POST':
        form = formset(request.POST)
        form.save()
        return render(request, 'attendance_daily.html', {'form': form})
    form = formset(queryset=Student.objects.filter(
        semester=sem, department=dept)[:10])
    return render(request, 'attendance_daily.html', {'form': form})


@user_passes_test(user_is_staff)
def show_result_by_semester(request, student_id, semester):
    student = Student.objects.get(pk=student_id)
    semester = Semester.objects.get(number=semester)
    results = Result.objects.filter(student_id=student_id,semester=semester)
    context = {'results': results, 'student': student}
    return render(request, 'result_in_detail.html', context)


@user_passes_test(user_is_staff)
def upload_subjects_csv(request):
    if request.user.has_perm('create_stuff'):
        template = 'add_subject_csv.html'
        prompt = {
            'order': 'Subject name, Subject Code'
        }
        if request.method == 'GET':
            return render(request, template, prompt)
        
        csv_file = request.FILES['file']
        if not csv_file.name.endswith('.csv'):
            messages.error(request, 'Please, upload a CSV file.')
        try:
            data_set = csv_file.read().decode('UTF-8')
            io_string = io.StringIO(data_set)
            next(io_string)
            # TODO: upload data for foreignkey also, and
            # create object for foreignkey if no data found.
            for column in csv.reader(io_string, delimiter=',', quotechar='|'):
                _, created = Subject.objects.update_or_create(
                    name=column[0],
                    subject_code=column[1]
                )
        except:
            pass
        context = {}
        return render(request, template, context)
    else:
        return render(request, 'permission_required.html')


def home(request):
    return HttpResponse("Welcome to Home page !!!!!!!!!!!!!!!!")




@user_passes_test(user_is_staff)
def student_result_view(request):
    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        semester = request.POST.get('semester')
        student = Student.objects.get(roll=student_id)
        res_semester = Semester.objects.get(number=semester)
        results = Result.objects.filter(student=student, semester=res_semester)
        ctx = {
            'semester': res_semester,
            'results': results,
            'student': student,
        }
        return render(request, 'result.html', ctx)
    else:
        return render(request, 'result.html')


@login_required
def add_student_view(request):
    """
    Allows only staff or admin users to add a student.
    """

    if not request.user.is_staff and not request.user.is_superuser:
        return HttpResponseForbidden("Only staff or admin can add students.")
    
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            pk = form.instance.pk
            return redirect('student_details', pk=pk)
    else:
        form = StudentForm()
    context = {'form': form}
    return render(request, 'addstudent.html', context)

# Custom permission check
def user_is_staff(user):
    return user.is_staff or user.is_superuser  # Allow both staff and admin

@user_passes_test(user_is_staff,login_url='login')      # Redirect if not staff/admin
def students_view(request):
    """
    Renders a list of all students along with their departments and semester combinations.
    Only accessible to staff or admin users.
    """
    all_students = Student.objects.select_related(
        'department', 'semester', 'ac_session').all()
    departments = Department.objects.select_related(
        'head').all()
    semesters = SemesterCombination.objects.select_related(
        'department', 'semester', 'batch').all()
    context = {'students': all_students,
               'departments': departments,
               'semesters': semesters}
    return render(request, 'students_list.html', context)



@user_passes_test(user_is_staff,login_url='login')      
def students_by_department_view(request, pk):
    '''Shows students filtered by department (given by primary key).
    Only accessible to staff or admin users.'''

    department = get_object_or_404(Department, pk=pk)

    # Fetch students from that department
    students = Student.objects.select_related('department', 'semester', 'ac_session').filter(department=department)
    
    # Fetch all semester combinations (optional to filter by dept)
    semesters = SemesterCombination.objects.select_related('department', 'semester', 'batch').all()

    context = {'students': students,'semesters': semesters}
    return render(request, 'students_by_department.html', context)

def is_staff_user(user):
    return user.is_staff or user.is_superuser

@login_required(login_url='login')
@user_passes_test(is_staff_user, login_url='home')
def update_student_view(request, pk):
    """
    Allows staff or admin to update student details.
    """
    student = get_object_or_404(Student, pk=pk)

    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            return redirect('student_details', pk=student.pk)
    else:
        form = StudentForm(instance=student)
    context = {'form': form, 'student': student}
    return render(request, 'update_student.html', context)


@login_required(login_url='login')
@user_passes_test(is_staff_user, login_url='home')
def student_detail_view(request, pk):
    """
    Shows detailed information about a student.
    """
    student = get_object_or_404(Student, pk=pk)

    # Try to get the student's subjects
    try:
        student_subject_qs = student.has_subjects()[0].subjects.all()
    except IndexError:
        student_subject_qs = None

    # Generate semester list up to current
    semesters = range(1, student.semester.number + 1)

    context = {
        'student': student,
        'subjects': student_subject_qs,
        'semesters': semesters,
    }

    return render(request, 'student_details.html', context)


@user_passes_test(user_is_staff)
def student_delete_view(request, pk):
    student = Student.objects.get(pk=pk)
    student.delete()
    return redirect('all_student')


@user_passes_test(user_is_staff)
def add_result_from_student_detail_view(request, pk):
    student = Student.objects.get(id=pk)
    if request.method == 'POST':
        subject = request.POST.get('subject')
        subject = Subject.objects.get(subject_code=int(subject))
        marks = request.POST.get('marks')
        semester = student.semester
        try:
            result = Result(
                subject=subject,
                marks=marks,
                semester=semester,
                student=student)
            result.save()
        except IntegrityError:
            return HttpResponse('This result already recorded!')

        return redirect('student_details', pk=pk)


# Custom check to allow staff or admin users
def user_is_staff(user):
    return user.is_staff or user.is_superuser

@user_passes_test(user_is_staff,login_url='login')
def teachers_view(request):
    """
    Displays a list of all teachers to staff or admin users.
    Redirects to login if unauthorized.
    """
    teachers = Teacher.objects.all()
    context = {'teachers': teachers}
    return render(request, 'teacher_list.html', context)


@login_required(login_url='login')
def add_teacher_view(request):
    """
    Displays a form to add a teacher.
    Only accessible to admin users (is_superuser).
    """
    if not request.user.is_superuser:
        return render(request, 'permission_required.html')  # or 
    if request.method == 'POST':
        form = TeacherForm(request.POST, request.FILES)
        if form.is_valid():
            teacher= form.save()
            
            return redirect('teacher_details', pk=teacher.pk)
    else:
        form = TeacherForm()
    context = {'form': form}
    return render(request, 'add_teacher.html', context)
    

@user_passes_test(user_is_staff, login_url='login')
def teacher_detail_view(request, pk):
    '''Displays detailed information about a specific teacher.
    Only accessible to staff or admin users.'''

    teacher = get_object_or_404(Teacher, pk=pk)
    context = {'teacher': teacher}
    return render(request, 'teacher_detail.html', context)


@login_required(login_url='login')
@user_passes_test(is_staff_user, login_url='home')
def update_teacher_view(request, pk):
    '''
    Allows staff or admin to update teacher information.'''
    teacher = get_object_or_404(Teacher, pk=pk)

    if request.method == 'POST':
        form = TeacherForm(request.POST, request.FILES, instance=teacher)
        if form.is_valid():
            form.save()
            return redirect('teacher_details', pk=teacher.pk)
    else:
        form = TeacherForm(instance=teacher)

    return render(request, 'update_teacher.html', {'form': form})


@user_passes_test(user_is_staff,login_url='login')
def teacher_delete_view(requset, pk):
    teacher = Teacher.objects.get(pk=pk)
    teacher.delete()
    return redirect('all_teacher')

@user_passes_test(user_is_staff)
def create_designation(request):
    '''Allows staff or admin to create a new teacher designation.'''
    if request.method == 'POST':
        form = TeacherDesignationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('designations')
    else:
        form = TeacherDesignationForm()
    context = {'form': form}
    return render(request, 'designation_create.html', context)


@login_required(login_url='login')
@user_passes_test(is_staff_user, login_url='home')
def designation_list_view(request):
    '''Displays a list of all teacher designations.
    Accessible only to staff or admin users.'''
    designations = Designation.objects.all()
    return render(request, 'designation_list.html', {'designation_list': designations})

@user_passes_test(user_is_staff)
def subject_set_view(request):
    """
    Create course here
    """
    if request.method == 'POST':
        subject_form = SubjectForm(request.POST)
        if subject_form.is_valid():
            subject_form.save()
    form = SubjectForm()
    context = {
        "form": form
    }
    return render(request, 'subject_set.html', context)



