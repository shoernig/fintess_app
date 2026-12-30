from datetime import date


def get_today():
    return date.today()


def calculate_calorie_balance(consumed, burned):
    return consumed - burned