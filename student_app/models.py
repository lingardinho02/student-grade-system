
from django.db import models


class Student(models.Model):
    GENDER_CHOICES = [
        ("남", "남"),
        ("여", "여"),
    ]

    student_id = models.CharField("학번", max_length=20, unique=True)
    name = models.CharField("이름", max_length=50)
    department = models.CharField("학과", max_length=80, default="데이터사이언스학과")
    gender = models.CharField("성별", max_length=1, choices=GENDER_CHOICES)

    class Meta:
        ordering = ["student_id"]
        verbose_name = "학생"
        verbose_name_plural = "학생"

    def __str__(self):
        return f"{self.name} ({self.student_id})"

    @property
    def average_score(self):
        scores = self.scores.exclude(score__isnull=True)
        result = scores.aggregate(avg=models.Avg("score"))["avg"]
        return round(result, 1) if result is not None else None


class Subject(models.Model):
    name = models.CharField("과목명", max_length=100, unique=True)
    professor = models.CharField("담당교수", max_length=80)
    textbook = models.CharField("교재명", max_length=150)
    class_time = models.CharField("수업시간", max_length=100)

    class Meta:
        ordering = ["id"]
        verbose_name = "과목"
        verbose_name_plural = "과목"

    def __str__(self):
        return self.name

    @property
    def average_score(self):
        result = self.scores.exclude(score__isnull=True).aggregate(
            avg=models.Avg("score")
        )["avg"]
        return round(result, 1) if result is not None else None

    @property
    def grade(self):
        average = self.average_score
        if average is None:
            return "-"
        if average >= 80:
            return "A"
        if average >= 60:
            return "B"
        return "C"


class Score(models.Model):
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name="scores", verbose_name="학생"
    )
    subject = models.ForeignKey(
        Subject, on_delete=models.CASCADE, related_name="scores", verbose_name="과목"
    )
    score = models.PositiveSmallIntegerField("점수", null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "subject"], name="unique_student_subject_score"
            ),
            models.CheckConstraint(
                condition=models.Q(score__isnull=True) | models.Q(score__lte=100),
                name="score_at_most_100",
            ),
        ]
        ordering = ["subject__id"]
        verbose_name = "성적"
        verbose_name_plural = "성적"

    def __str__(self):
        return f"{self.student.name} - {self.subject.name}: {self.score}"

    @property
    def grade(self):
        if self.score is None:
            return "-"
        if self.score >= 80:
            return "A"
        if self.score >= 60:
            return "B"
        return "C"
