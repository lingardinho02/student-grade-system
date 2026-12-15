from django.contrib import admin
from .models import Score, Student, Subject


class ScoreInline(admin.TabularInline):
    model = Score
    extra = 0


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_id", "name", "department", "gender")
    search_fields = ("student_id", "name")
    inlines = [ScoreInline]


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "professor", "textbook", "class_time")
    search_fields = ("name", "professor")


@admin.register(Score)
class ScoreAdmin(admin.ModelAdmin):
    list_display = ("student", "subject", "score")
    list_filter = ("subject",)
    search_fields = ("student__name", "student__student_id", "subject__name")
