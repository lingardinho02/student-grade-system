from django.core.management.base import BaseCommand
from student_app.models import Score, Student, Subject


class Command(BaseCommand):
    help = "데모용 과목과 학생 10명을 생성합니다."

    def handle(self, *args, **options):
        subjects_data = [
            ("객체지향 프로그래밍", "정영규", "객체지향 프로그래밍 교재", "월 1-2교시"),
            ("인터넷 프로그래밍", "정영규", "인터넷 프로그래밍 강의자료", "화 3-4교시"),
            ("데이터베이스", "담당교수", "데이터베이스 교재", "수 1-2교시"),
            ("분산처리기초", "담당교수", "분산처리기초 교재", "목 3-4교시"),
            ("물리학 1", "담당교수", "대학물리학", "금 1-2교시"),
        ]
        subjects = []
        for name, professor, textbook, class_time in subjects_data:
            subject, _ = Subject.objects.get_or_create(
                name=name,
                defaults={"professor": professor, "textbook": textbook, "class_time": class_time},
            )
            subjects.append(subject)

        students_data = [
            ("20260001", "태조", "남"),
            ("20260002", "정조", "남"),
            ("20260003", "대정", "여"),
            ("20260004", "세종", "남"),
            ("20260005", "문종", "남"),
            ("20260006", "단종", "남"),
            ("20260007", "세조", "남"),
            ("20260008", "예종", "여"),
            ("20260009", "성종", "남"),
            ("20260010", "연산군", "남"),
        ]
        for student_id, name, gender in students_data:
            student, _ = Student.objects.get_or_create(
                student_id=student_id,
                defaults={"name": name, "department": "데이터사이언스학과", "gender": gender},
            )
            for subject in subjects:
                Score.objects.get_or_create(student=student, subject=subject)

        self.stdout.write(self.style.SUCCESS("데모 과목 5개와 학생 10명 준비 완료"))
