from django import forms
from django.contrib.auth.models import User,Group
from .models import Department, Semester, AcademicSession, Section, Course, CourseAttendance, CourseAssignToTeacher, CourseAssignToStudent, Student, Teacher, Designation,Subject
from crispy_forms.helper import FormHelper
from crispy_forms.bootstrap import Tab, TabHolder
from crispy_forms.layout import Layout, Field, ButtonHolder, Submit

class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(label='Password',widget=forms.PasswordInput)
    password2 = forms.CharField(label='Retype Password',widget=forms.PasswordInput)
    is_staff = forms.BooleanField(required=False, label='As Staff or Teacher ')
    is_superuser = forms.BooleanField(required=False, label='As Admin status')
    is_student = forms.BooleanField(required=False, label='As Student status')

    class Meta:
        model = User
        fields = ('username', 'first_name', 'email', 'is_staff', 'is_superuser')

    def clean_password2(self):
        cd = self.cleaned_data
        if cd['password'] != cd['password2']:
            raise forms.ValidationError('Password didn\'t match!')
        return cd['password2']
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])

        if commit:
            user.save()

            # Add user to "student" group if checked
            if self.cleaned_data.get('is_student'):
                student_group, created = Group.objects.get_or_create(name='student')
                user.groups.add(student_group)

        return user
    
class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = '__all__'
    
class SemesterForm(forms.ModelForm):
    class Meta:
        model = Semester
        fields = '__all__'

class AcademicSessionForm(forms.ModelForm):
    class Meta:
        model = AcademicSession
        fields = '__all__'

class SectionForm(forms.ModelForm):
    class Meta:
        model = Section
        fields = '__all__'

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = '__all__'

class CourseAttendanceForm(forms.ModelForm):
    class Meta:
        model = CourseAttendance
        fields = '__all__'

class CourseAssignToTeacherForm(forms.ModelForm):
    class Meta:
        model = CourseAssignToTeacher
        fields = '__all__'

class CourseAssignToStudentForm(forms.ModelForm):
    class Meta:
        model = CourseAssignToStudent
        fields = '__all__'

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'name','photo','date_of_birth','roll','registration_number','department','semester','ac_session','mobile','guardian_mobile','email',]
        widgets = {
            'date_of_birth': forms.TextInput({'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super(StudentForm, self).__init__(*args, **kwargs)
        self.helper = FormHelper(self)
        self.helper.layout = Layout(
            TabHolder(
                Tab('Personal Info',
                    'name',
                    'photo',
                    'date_of_birth',
                    'email',
                    'mobile',
                    'guardian_mobile',
                    ),
                Tab('Departmental Info',
                    Field('department', css_class="extra"),
                    Field('semester',),
                    Field('ac_session',)
                    ),
                Tab('Board Info',
                    Field('roll', css_class="extra"),
                    Field('registration_number',),
                    )
            ),
            ButtonHolder(
                Submit('submit', 'Admit Student',
                       css_class='float-right btn-dark mr-3')
            )
        )

class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = ['name', 'photo', 'date_of_birth',
                  'designation', 'expertise',
                  'mobile', 'email', ]
        widgets = {
            'date_of_birth': forms.TextInput({'type': 'date'}),
        }


class TeacherDesignationForm(forms.ModelForm):
    class Meta:
        model = Designation
        fields = '__all__'

class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = '__all__'

