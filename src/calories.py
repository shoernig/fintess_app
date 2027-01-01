SPORTS = {
    "Padel": {
        "normal": 6.5,
        "intensiv": 8.0
    },
    "Bouldern": {
        "normal": 5.5,
        "intensiv": 7.0
    },
    "Badminton": {
        "normal": 5.5,
        "intensiv": 7.0
    },
    "Fitnessstudio": {
        "normal": 4.0,
        "intensiv": 6.0
    },
    "Spazieren": {
        "normal": 3.5,
        "intensiv": 4.5
    }
}


def calculate_calories(weight, duration, met):

    calories = (
        met * 3.5 * weight / 200 * duration
    )

    return round(calories)


def estimate_activity_calories(
    sport,
    intensity,
    weight,
    duration
):

    met = SPORTS[sport][intensity]

    return calculate_calories(
        weight,
        duration,
        met
    )