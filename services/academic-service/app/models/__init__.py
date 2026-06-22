"""Modèles SQLAlchemy 2.0 — mapping ORM des tables MySQL.

Réexporte les entités pour permettre `from app.models import Filiere, ...`.
"""
from app.models.entities import (
    Base, Department, Filiere, Module, Professor, Student,
    Schedule, Exam, Grade, FaqCategory, FaqItem, Announcement, Event, Club, ModuleTeacher,
    User, Review,
)

__all__ = [
    "Base", "Department", "Filiere", "Module", "Professor", "Student",
    "Schedule", "Exam", "Grade", "FaqCategory", "FaqItem", "Announcement",
    "Event", "Club", "ModuleTeacher", "User", "Review",
]
