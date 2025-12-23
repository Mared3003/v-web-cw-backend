import base64
from typing import Any, Dict, List

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction

from courses.models import (
    AnswerOption,
    Course,
    Lesson,
    Material,
    Module,
    Question,
    Survey,
)

PLACEHOLDER_LOGO = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGP4z/C/HwAFgwJ/l4SS2gAAAABJRU5ErkJggg=="
)

COURSE_SLUG = "python-foundations"

COURSE_DATA: Dict[str, Any] = {
    "title": "Python Foundations",
    "short_description": "Быстрый старт по основам Python для начинающих.",
    "description": (
        "Пошаговый курс, который поможет уверенно освоить синтаксис Python,"
        " работу с коллекциями, функциями и базовыми инструментами стандартной библиотеки."
    ),
    "programming_language": Course.PROGRAMMING_LANGUAGE_PYTHON,
    "level": Course.LEVEL_BEGINNER,
    "is_published": True,
    "certificate_available": True,
    "main_color": "#3477eb",
}

COURSE_STRUCTURE: List[Dict[str, Any]] = [
    {
        "title": "Базовый синтаксис",
        "description": "Изучаем основы языка и типы данных.",
        "order": 1,
        "lessons": [
            {
                "title": "Переменные и типы",
                "description": "Понимание базовых типов данных и работы с переменными.",
                "order": 1,
                "materials": [
                    {
                        "title": "Конспект по типам данных",
                        "description": "Обзор int, float, bool и str.",
                        "language": Material.LANGUAGE_RU,
                        "link": "https://docs.python.org/3/library/stdtypes.html",
                        "material_type": Material.MATERIAL_TYPE_TEXT,
                    },
                    {
                        "title": "Видео: переменные в Python",
                        "description": "Короткое видео с примерами кода.",
                        "language": Material.LANGUAGE_RU,
                        "link": "https://www.youtube.com/watch?v=_uQrJ0TkZlc",
                        "material_type": Material.MATERIAL_TYPE_VIDEO,
                    },
                ],
                "survey": {
                    "title": "Квиз по типам данных",
                    "description": "Проверь себя перед переходом к коллекциям.",
                    "questions": [
                        {
                            "text": "Какой тип данных возвращает выражение 5 / 2?",
                            "is_multiple_choice": False,
                            "order": 1,
                            "options": [
                                {"text": "int", "is_correct": False},
                                {"text": "float", "is_correct": True},
                                {"text": "decimal", "is_correct": False},
                            ],
                        },
                        {
                            "text": "Какие из перечисленных значений являются истинными?",
                            "is_multiple_choice": True,
                            "order": 2,
                            "options": [
                                {"text": "0", "is_correct": False},
                                {"text": "\"0\"", "is_correct": True},
                                {"text": "[]", "is_correct": False},
                                {"text": "[0]", "is_correct": True},
                            ],
                        },
                    ],
                },
            },
            {
                "title": "Коллекции и циклы",
                "description": "Практика со списками, словарями и циклами.",
                "order": 2,
                "materials": [
                    {
                        "title": "Справочник по list/dict",
                        "description": "Часто используемые методы и паттерны.",
                        "language": Material.LANGUAGE_RU,
                        "link": "https://realpython.com/python-lists-tuples/",
                        "material_type": Material.MATERIAL_TYPE_TEXT,
                    },
                    {
                        "title": "Видео: циклы for и while",
                        "description": "Понимание управления потоком.",
                        "language": Material.LANGUAGE_RU,
                        "link": "https://www.youtube.com/watch?v=6iF8Xb7Z3wQ",
                        "material_type": Material.MATERIAL_TYPE_VIDEO,
                    },
                ],
            },
        ],
    },
    {
        "title": "Функции и модули",
        "description": "Учимся разбивать код на повторно используемые блоки.",
        "order": 2,
        "lessons": [
            {
                "title": "Определение функций",
                "description": "Аргументы, значения по умолчанию и аннотации типов.",
                "order": 1,
                "materials": [
                    {
                        "title": "Документация по функциям",
                        "description": "Как работают args/kwargs и замыкания.",
                        "language": Material.LANGUAGE_RU,
                        "link": "https://realpython.com/defining-your-own-python-function/",
                        "material_type": Material.MATERIAL_TYPE_TEXT,
                    },
                ],
                "survey": {
                    "title": "Квиз по функциям",
                    "description": "Проверь знание сигнатур и областей видимости.",
                    "questions": [
                        {
                            "text": "Что вернёт функция без оператора return?",
                            "is_multiple_choice": False,
                            "order": 1,
                            "options": [
                                {"text": "Пустую строку", "is_correct": False},
                                {"text": "0", "is_correct": False},
                                {"text": "None", "is_correct": True},
                            ],
                        }
                    ],
                },
            },
            {
                "title": "Работа с модулями",
                "description": "Импорт стандартных библиотек и организация проекта.",
                "order": 2,
                "materials": [
                    {
                        "title": "Обзор стандартной библиотеки",
                        "description": "os, pathlib, itertools и др.",
                        "language": Material.LANGUAGE_RU,
                        "link": "https://docs.python.org/3/tutorial/modules.html",
                        "material_type": Material.MATERIAL_TYPE_TEXT,
                    }
                ],
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Создаёт демонстрационный курс по Python со связанными сущностями."

    @transaction.atomic
    def handle(self, *args: Any, **options: Any) -> None:
        course = self._upsert_course()
        created_modules = self._sync_modules(course)
        self.stdout.write(self.style.SUCCESS(f"Курс '{course.title}' готов."))
        self.stdout.write(
            self.style.SUCCESS(f"Модулей обновлено/создано: {created_modules}.")
        )

    def _upsert_course(self) -> Course:
        course = Course.objects.filter(slug=COURSE_SLUG).first()
        if course is None:
            course = Course(slug=COURSE_SLUG, **COURSE_DATA)
            course.logo.save(
                "python-course-logo.png",
                ContentFile(PLACEHOLDER_LOGO),
                save=False,
            )
            course.save()
            return course

        for field, value in COURSE_DATA.items():
            setattr(course, field, value)
        course.save(update_fields=list(COURSE_DATA.keys()))

        if not course.logo:
            course.logo.save(
                "python-course-logo.png",
                ContentFile(PLACEHOLDER_LOGO),
                save=True,
            )
        return course

    def _sync_modules(self, course: Course) -> int:
        updated = 0
        for module_data in COURSE_STRUCTURE:
            module, _ = Module.objects.update_or_create(
                course=course,
                order=module_data["order"],
                defaults={
                    "title": module_data["title"],
                    "description": module_data.get("description", ""),
                },
            )
            updated += 1
            self._sync_lessons(module, module_data.get("lessons", []))
        return updated

    def _sync_lessons(self, module: Module, lessons_data: List[Dict[str, Any]]) -> None:
        for lesson_data in lessons_data:
            lesson, _ = Lesson.objects.update_or_create(
                module=module,
                order=lesson_data["order"],
                defaults={
                    "title": lesson_data["title"],
                    "description": lesson_data.get("description", ""),
                },
            )
            self._sync_materials(lesson, lesson_data.get("materials", []))
            survey_data = lesson_data.get("survey")
            if survey_data:
                survey = self._build_survey(survey_data)
                lesson.surveys.set([survey])
            else:
                lesson.surveys.clear()

    def _sync_materials(
        self, lesson: Lesson, materials_data: List[Dict[str, Any]]
    ) -> None:
        for material_data in materials_data:
            Material.objects.update_or_create(
                lesson=lesson,
                title=material_data["title"],
                defaults={
                    "description": material_data.get("description", ""),
                    "language": material_data["language"],
                    "link": material_data.get("link"),
                    "material_type": material_data["material_type"],
                },
            )

    def _build_survey(self, survey_data: Dict[str, Any]) -> Survey:
        survey, _ = Survey.objects.update_or_create(
            title=survey_data["title"],
            defaults={
                "description": survey_data.get("description", ""),
                "is_active": True,
            },
        )
        survey.questions.all().delete()
        for question_data in survey_data.get("questions", []):
            question = Question.objects.create(
                survey=survey,
                text=question_data["text"],
                is_multiple_choice=question_data.get("is_multiple_choice", False),
                order=question_data.get("order", 0),
            )
            AnswerOption.objects.bulk_create(
                [
                    AnswerOption(
                        question=question,
                        text=option["text"],
                        is_correct=option.get("is_correct", False),
                    )
                    for option in question_data.get("options", [])
                ]
            )
        return survey
