from enum import StrEnum


class ExperienceType(StrEnum):
    NO_EXPERIENCE = "noExperience"
    BETWEEN_1_AND_3 = "between1And3"
    BETWEEN_3_AND_6 = "between3And6"
    MORE_THAN_6 = "moreThan6"


class EducationGrade(StrEnum):
    BASIC_GENERAL_EDUCATION = "basic_general_education"
    SECONDARY_GENERAL_EDUCATION = "secondary_general_education"
    SECONDARY_PROFESSIONAL_EDUCATION = "secondary_professional_education"
    BACHELOR = "bachelor"
    SPECIALIST = "specialist"
    MASTER = "master"
    POSTGRADUATE_STUDIES = "postgraduate_studies"
    OTHER = "other"
