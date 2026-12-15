
from django.urls import path
from . import views

urlpatterns = [
    path("", views.student_list, name="student_list"),

    # 학생 관리
    path("students/add/", views.student_create, name="student_create"),
    path("students/search/", views.student_search, name="student_search"),

    # 학생 상세정보
    path(
        "students/<int:student_id>/",
        views.student_detail,
        name="student_detail"
    ),

    # 기존 학생 기본정보 수정
    path(
        "students/<int:student_id>/edit/",
        views.student_edit,
        name="student_edit"
    ),

    # 기존 학생 성적 수정
    path(
        "students/<int:student_id>/scores/manage/",
        views.student_score_manage,
        name="student_score_manage"
    ),

    # 개별 성적 수정
    path(
        "scores/<int:score_id>/update/",
        views.score_update,
        name="score_update"
    ),

    # 과목 관리
    path("subjects/", views.subject_list, name="subject_list"),
    path("subjects/add/", views.subject_create, name="subject_create"),
    path(
        "subjects/<int:subject_id>/",
        views.subject_detail,
        name="subject_detail"
    ),
    path(
        "subjects/<int:subject_id>/delete/",
        views.subject_delete,
        name="subject_delete"
    ),
]
