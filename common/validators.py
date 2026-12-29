from datetime import date

from rest_framework.exceptions import ValidationError


def validate_age(token):
    birthdate = token.get("birthdate")

    if not birthdate:
        raise ValidationError("Укажите дату рождения, чтобы создать продукт.")

    birthdate = date.fromisoformat(birthdate)
    today = date.today()
    age = today.year - birthdate.year

    # день рождения в этом году ещё не наступил
    if (today.month, today.day) < (birthdate.month, birthdate.day):
        age -= 1

    if age < 18:
        raise ValidationError("Вам должно быть 18 лет, чтобы создать продукт.")
