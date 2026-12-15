# Generated for the student grade management project.
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Student",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("student_id", models.CharField(max_length=20, unique=True, verbose_name="학번")),
                ("name", models.CharField(max_length=50, verbose_name="이름")),
                ("department", models.CharField(default="데이터사이언스학과", max_length=80, verbose_name="학과")),
                ("gender", models.CharField(choices=[("남", "남"), ("여", "여")], max_length=1, verbose_name="성별")),
            ],
            options={"ordering": ["student_id"], "verbose_name": "학생", "verbose_name_plural": "학생"},
        ),
        migrations.CreateModel(
            name="Subject",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100, unique=True, verbose_name="과목명")),
                ("professor", models.CharField(max_length=80, verbose_name="담당교수")),
                ("textbook", models.CharField(max_length=150, verbose_name="교재명")),
                ("class_time", models.CharField(max_length=100, verbose_name="수업시간")),
            ],
            options={"ordering": ["id"], "verbose_name": "과목", "verbose_name_plural": "과목"},
        ),
        migrations.CreateModel(
            name="Score",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("score", models.PositiveSmallIntegerField(blank=True, null=True, verbose_name="점수")),
                ("student", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="scores", to="student_app.student", verbose_name="학생")),
                ("subject", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="scores", to="student_app.subject", verbose_name="과목")),
            ],
            options={"ordering": ["subject__id"], "verbose_name": "성적", "verbose_name_plural": "성적"},
        ),
        migrations.AddConstraint(
            model_name="score",
            constraint=models.UniqueConstraint(fields=("student", "subject"), name="unique_student_subject_score"),
        ),
        migrations.AddConstraint(
            model_name="score",
            constraint=models.CheckConstraint(condition=models.Q(("score__isnull", True), ("score__lte", 100), _connector="OR"), name="score_at_most_100"),
        ),
    ]
