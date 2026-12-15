
import logging

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render, reverse
from django.views.decorators.http import require_POST

from .forms import StudentForm, StudentSearchForm, SubjectForm
from .models import Score, Student, Subject

logger = logging.getLogger("student_app")


def student_list(request):
    """첫 화면: 학생 목록과 시스템 요약을 표시한다."""
    students = Student.objects.all()
    return render(request, "student_app/student_list.html", {
        "students": students,
        "student_count": students.count(),
        "subject_count": Subject.objects.count(),
    })


def student_detail(request, student_id):
    """학생 기본정보를 표시하고 선택했을 때만 성적표를 보여준다."""
    student = get_object_or_404(Student, pk=student_id)

    show_scores = request.GET.get("show_scores") == "1"

    scores = []
    if show_scores:
        scores = student.scores.select_related("subject").all()

    return render(request, "student_app/student_detail.html", {
        "students": Student.objects.all(),
        "student": student,
        "scores": scores,
        "show_scores": show_scores,
    })


@transaction.atomic
def student_create(request):
    """신규 학생을 등록하고 모든 과목의 빈 성적 행을 만든다."""
    subjects = Subject.objects.all()

    if request.method == "POST":
        form = StudentForm(request.POST)

        if form.is_valid():
            student = form.save()

            for subject in subjects:
                raw_score = request.POST.get(
                    f"score_{subject.id}", ""
                ).strip()

                score_value = int(raw_score) if raw_score else None

                if score_value is not None and not 0 <= score_value <= 100:
                    form.add_error(
                        None,
                        f"{subject.name} 점수는 0~100 사이여야 합니다."
                    )
                    transaction.set_rollback(True)

                    return render(request, "student_app/student_form.html", {
                        "students": Student.objects.all(),
                        "form": form,
                        "subjects": subjects,
                    })

                Score.objects.create(
                    student=student,
                    subject=subject,
                    score=score_value
                )

            logger.info("Student created: %s", student.student_id)
            messages.success(request, f"{student.name} 학생이 등록되었습니다.")

            return redirect("student_detail", student_id=student.id)

    else:
        form = StudentForm()

    return render(request, "student_app/student_form.html", {
        "students": Student.objects.all(),
        "form": form,
        "subjects": subjects,
    })


def student_search(request):
    """기존 학생을 기본정보 조건으로 검색한다."""
    form = StudentSearchForm(request.GET or None)
    students = Student.objects.none()

    if request.GET and form.is_valid():
        students = Student.objects.all()

        student_id = form.cleaned_data["student_id"].strip()
        name = form.cleaned_data["name"].strip()
        department = form.cleaned_data["department"].strip()
        gender = form.cleaned_data["gender"]

        if student_id:
            students = students.filter(student_id__icontains=student_id)

        if name:
            students = students.filter(name__icontains=name)

        if department:
            students = students.filter(department__icontains=department)

        if gender:
            students = students.filter(gender=gender)

    return render(request, "student_app/student_search.html", {
        "students": Student.objects.all(),
        "form": form,
        "results": students,
        "searched": bool(request.GET),
    })


def student_edit(request, student_id):
    """기존 학생의 기본정보를 수정한다."""
    student = get_object_or_404(Student, pk=student_id)

    if request.method == "POST":
        form = StudentForm(request.POST, instance=student)

        if form.is_valid():
            form.save()

            logger.info(
                "Student updated: %s",
                student.student_id
            )

            messages.success(
                request,
                f"{student.name} 학생의 기본정보가 수정되었습니다."
            )

            return redirect("student_detail", student_id=student.id)

    else:
        form = StudentForm(instance=student)

    return render(request, "student_app/student_edit.html", {
        "students": Student.objects.all(),
        "student": student,
        "form": form,
    })


@transaction.atomic
def student_score_manage(request, student_id):
    """기존 학생의 모든 과목 성적을 한 화면에서 수정한다."""
    student = get_object_or_404(Student, pk=student_id)

    # 혹시 성적 데이터가 없는 과목이 있으면 빈 성적 행을 만든다.
    for subject in Subject.objects.all():
        Score.objects.get_or_create(
            student=student,
            subject=subject,
            defaults={"score": None}
        )

    scores = list(
        Score.objects.filter(student=student)
        .select_related("subject")
        .order_by("subject__id")
    )

    if request.method == "POST":
        new_scores = {}
        error_message = None

        # 먼저 모든 점수를 검사한다.
        for item in scores:
            raw_score = request.POST.get(
                f"score_{item.id}", ""
            ).strip()

            if raw_score == "":
                new_scores[item.id] = None
                continue

            try:
                value = int(raw_score)
            except ValueError:
                error_message = f"{item.subject.name}: 점수는 숫자로 입력해야 합니다."
                break

            if not 0 <= value <= 100:
                error_message = f"{item.subject.name}: 점수는 0~100 사이여야 합니다."
                break

            new_scores[item.id] = value

        # 하나라도 잘못 입력하면 저장하지 않는다.
        if error_message:
            messages.error(request, error_message)
        else:
            for item in scores:
                item.score = new_scores[item.id]
                item.save()

            logger.info("Scores updated: student=%s", student.student_id)
            messages.success(request, f"{student.name} 학생의 성적이 저장되었습니다.")

            return redirect(
                "student_score_manage",
                student_id=student.id
            )

    return render(request, "student_app/student_score_manage.html", {
        "students": Student.objects.all(),
        "student": student,
        "scores": scores,
    })


@require_POST
def score_update(request, score_id):
    """기존 개별 성적 수정 기능을 유지한다."""
    score_obj = get_object_or_404(Score, pk=score_id)
    raw_score = request.POST.get("score", "").strip()

    if raw_score == "":
        score_obj.score = None
    else:
        try:
            value = int(raw_score)
        except ValueError:
            messages.error(request, "점수는 숫자로 입력해야 합니다.")
            return redirect(
                reverse("student_detail", args=[score_obj.student_id])
                + "?show_scores=1"
            )

        if not 0 <= value <= 100:
            messages.error(request, "점수는 0점부터 100점까지 입력할 수 있습니다.")
            return redirect(
                reverse("student_detail", args=[score_obj.student_id])
                + "?show_scores=1"
            )

        score_obj.score = value

    score_obj.save()

    logger.info(
        "Score updated: student=%s subject=%s",
        score_obj.student_id,
        score_obj.subject_id
    )

    messages.success(request, "성적이 저장되었습니다.")

    return redirect(
        reverse("student_detail", args=[score_obj.student_id])
        + "?show_scores=1"
    )


def subject_list(request):
    subjects = Subject.objects.all()

    return render(request, "student_app/subject_list.html", {
        "students": Student.objects.all(),
        "subjects": subjects,
    })


def subject_detail(request, subject_id):
    subject = get_object_or_404(Subject, pk=subject_id)

    return render(request, "student_app/subject_detail.html", {
        "students": Student.objects.all(),
        "subject": subject,
    })


@transaction.atomic
def subject_create(request):
    """과목을 추가하고 기존 모든 학생에게 빈 성적 행을 만든다."""
    if request.method == "POST":
        form = SubjectForm(request.POST)

        if form.is_valid():
            subject = form.save()

            for student in Student.objects.all():
                Score.objects.create(
                    student=student,
                    subject=subject,
                    score=None
                )

            logger.info("Subject created: %s", subject.name)
            messages.success(request, f"{subject.name} 과목이 추가되었습니다.")

            return redirect("subject_list")

    else:
        form = SubjectForm()

    return render(request, "student_app/subject_form.html", {
        "students": Student.objects.all(),
        "form": form,
        "page_title": "과목 추가",
    })


@require_POST
def subject_delete(request, subject_id):
    subject = get_object_or_404(Subject, pk=subject_id)
    name = subject.name

    subject.delete()

    logger.info("Subject deleted: %s", name)
    messages.success(
        request,
        f"{name} 과목과 연결된 성적 정보가 삭제되었습니다."
    )

    return redirect("subject_list")
