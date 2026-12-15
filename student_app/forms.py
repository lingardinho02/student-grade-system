
from django import forms
from .models import Student, Subject


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["student_id", "name", "department", "gender"]
        widgets = {
            "student_id": forms.TextInput(attrs={"class": "form-control", "placeholder": "예: 20261234"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "department": forms.TextInput(attrs={"class": "form-control"}),
            "gender": forms.Select(attrs={"class": "form-select"}),
        }


class StudentSearchForm(forms.Form):
    student_id = forms.CharField(
        label="학번",
        required=False,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "학번 입력"
        })
    )

    name = forms.CharField(
        label="이름",
        required=False,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "이름 입력"
        })
    )

    department = forms.CharField(
        label="학과",
        required=False,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "학과 입력"
        })
    )

    gender = forms.ChoiceField(
        label="성별",
        required=False,
        choices=[("", "전체")] + Student.GENDER_CHOICES,
        widget=forms.Select(attrs={
            "class": "form-select"
        })
    )


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ["name", "professor", "textbook", "class_time"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "professor": forms.TextInput(attrs={"class": "form-control"}),
            "textbook": forms.TextInput(attrs={"class": "form-control"}),
            "class_time": forms.TextInput(attrs={"class": "form-control"}),
        }
