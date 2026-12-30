# src/food_database.py

# Website values per serving: calories, protein (g), and serving weight (g).
PREPMYMEAL_HIGH_PROTEIN_RECIPES = {
    "Protein Pasta Chili Cheese (XL, 2 Portionen)": (606, 42, 500),
    "Chicken Teriyaki (XL, 2 Portionen)": (474, 43, 500),
    "Gebratener Reis in Erdnusssauce (XL, 2 Portionen)": (585, 43, 500),
    "Asia Nudeln in Erdnusssauce (XL, 2 Portionen)": (570, 43, 500),
    "Paella (XL, 2 Portionen)": (490, 40, 500),
    "Vegane Protein Pasta Bolognese (XL, 2 Portionen)": (552, 41, 500),
    "Hähnchen Bowl Buffalo-Style (XL, 2 Portionen)": (460, 41, 500),
    "Bratkartoffeln mit Hähnchen (XL, 2 Portionen)": (410, 43, 500),
    "Käsespätzle mit Hähnchen (XL, 2 Portionen)": (690, 55, 500),
    "Protein Pasta All'Alfredo (XL, 2 Portionen)": (580, 60, 500),
    "Protein Pasta al Salmone mit Blattspinat und Cherrytomaten (XL)": (
        565,
        47,
        500,
    ),
    "Butter Chicken (XL, 2 Portionen)": (625, 45, 500),
    "Hähnchen Fajita Bowl (XL, 2 Portionen)": (550, 55, 500),
    "Noodles Asian Style (XL, 2 Portionen)": (510, 48, 500),
    "Protein Pasta Bolognese (XL, 2 Portionen)": (630, 43, 500),
    "Red Thai Curry (XL, 2 Portionen)": (555, 43, 500),
    "Hähnchen Bowl Thai (XL, 2 Portionen)": (330, 50, 500),
    "Hähnchen, Reis, Brokkoli (XL, 2 Portionen)": (455, 42, 500),
    "Süßkartoffel Hähnchen Bowl (XL, 2 Portionen)": (405, 41, 500),
    "Protein Pizza Spicy Beef Salami": (853, 59, 420),
    "Protein Pizza Chicken & Peppers": (885, 65, 500),
    "Pizza Tonno & Cipolla": (920, 57, 520),
    "Protein Pizza Margherita": (784, 50, 390),
    "Athletes Line: Hähnchen, Reis, Zucchini & Paprika": (554, 37, 450),
    "Athletes Line: Garnele, Reis & Spinat": (505, 35, 495),
    "Athletes Line: Hähnchen Reis Brokkoli": (545, 41, 450),
    "Tikka Masala": (630, 46, 500),
    "Athletes Line x Alex Kukla": (385, 48, 500),
    "Athletes Line x Urs Kalecinski": (540, 54, 450),
    "Protein Pasta alla Panna": (645, 55, 500),
    "Hähnchen nach Döner-Art": (597, 46, 510),
    "Linguine Aglio e Olio": (691, 45, 470),
    "Gnocchi mit Lachs": (653, 36, 480),
    "Athletes Line: Hähnchen, Reis & grüner Spargel": (543, 38, 460),
    "Reisnudeln in Kokossauce": (605, 45, 500),
    "Athletes Line: Rinderstreifen": (482, 50, 450),
    "Lasagne": (603, 44, 440),
    "Burrito Bowl": (625, 45, 500),
    "Mac & Cheese mit Hähnchen": (755, 44, 475),
    "Hähnchen, Reis, Brokkoli": (595, 38.5, 500),
    "Süßkartoffel Hähnchen Bowl": (515, 55, 500),
    "Fisch in Satay Sauce": (599, 45, 450),
    "Chili Nudeln asiatischer Art": (605, 43, 500),
    "Gai Pad Med Mamuang mit Reis": (620, 43, 500),
    "Hähnchen mit Rotkohl & Spätzle": (494, 43, 470),
    "Hähnchen mit Hummus": (701, 54, 490),
    "Reisnudeln mit Hähnchen": (720, 47, 500),
    "Cheeseburger Bowl": (555, 39, 470),
    "Hähnchen im Kokosmantel": (465, 45, 500),
    "Kokos-Chili mit Lemongrassoße": (612, 48, 440),
    "Hähnchen mit Gemüse und Käse": (504, 56, 400),
    "Thai Pa Naeng mit Hähnchenbrust": (449, 48, 440),
    "Hähnchen mit Käse überbacken": (484, 48, 400),
    "Gelbes Curry mit Hähnchenbrust": (558, 44, 440),
    "Rotes Hähnchen Curry": (619, 49, 410),
    "Hähnchenbrust mit Pilzrahmsoße": (483, 43.2, 460),
}

FOOD_DATABASE = {

    "Milchprodukte": {
        "Magerquark": (67, 12.5, 250),
        "Skyr": (63, 11, 200),
        "Griechischer Joghurt 2%": (73, 9, 200),
        "Naturjoghurt": (62, 3.5, 200),
        "Hüttenkäse": (98, 12.5, 150),
        "Harzer Käse": (125, 30, 50),
        "Mozzarella": (250, 18, 125),
        "Gouda": (356, 25, 30),
        "Emmentaler": (380, 28, 30),
        "Parmesan": (402, 32, 20),
        "Milch 1,5%": (47, 3.4, 250),
        "Kefir": (55, 3.5, 250),
        "Protein Pudding": (80, 10, 200),
        "Protein Joghurt": (75, 10, 200),
    },

    "Fleisch": {
        "Hähnchenbrust": (110, 23, 150),
        "Putenbrust": (110, 24, 150),
        "Rindersteak": (170, 22, 150),
        "Rinderhackfleisch": (220, 20, 150),
        "Mageres Rinderhack": (150, 21, 150),
        "Schweinefilet": (120, 22, 150),
        "Schinken": (110, 20, 50),
        "Kochschinken": (110, 19, 50),
        "Salami": (400, 22, 30),
        "Hähnchenbrustaufschnitt": (110, 22, 50),
        "Bratwurst": (300, 14, 100),
    },

    "Fisch & Meeresfrüchte": {
        "Lachs": (208, 20, 150),
        "Thunfisch in Wasser": (116, 26, 130),
        "Thunfisch in Öl": (190, 25, 130),
        "Kabeljau": (82, 18, 150),
        "Forelle": (150, 20, 150),
        "Garnelen": (95, 20, 150),
        "Makrele": (205, 19, 150),
        "Fischstäbchen": (220, 12, 150),
    },

    "Eier": {
        "Ei": (143, 13, 60),
        "Gekochtes Ei": (143, 13, 60),
        "Rührei": (170, 12, 150),
        "Omelett": (160, 11, 150),
        "Eiweiß": (52, 11, 100),
    },

    "Pflanzliche Proteine": {
        "Naturtofu": (145, 16, 150),
        "Räuchertofu": (180, 19, 150),
        "Tempeh": (195, 20, 150),
        "Seitan": (140, 25, 150),
        "Edamame": (122, 12, 150),
        "Sojagranulat": (330, 50, 50),
    },

    "Hülsenfrüchte": {
        "Linsen gekocht": (116, 9, 150),
        "Rote Linsen trocken": (350, 25, 75),
        "Kichererbsen gekocht": (164, 9, 150),
        "Kidneybohnen": (110, 8, 150),
        "Weiße Bohnen": (110, 8, 150),
        "Erbsen": (80, 5, 150),
        "Schwarze Bohnen": (130, 9, 150),
    },

    "Nüsse & Samen": {
        "Mandeln": (580, 21, 30),
        "Erdnüsse": (570, 26, 30),
        "Cashews": (550, 18, 30),
        "Walnüsse": (650, 15, 30),
        "Pistazien": (560, 20, 30),
        "Kürbiskerne": (560, 30, 20),
        "Chiasamen": (450, 17, 15),
        "Leinsamen": (530, 18, 15),
        "Erdnussbutter": (600, 25, 20),
    },

    "Getreide & Brot": {
        "Haferflocken": (370, 13, 60),
        "Vollkornbrot": (230, 9, 100),
        "Roggenbrot": (210, 6, 100),
        "Toast": (260, 8, 60),
        "Vollkornnudeln gekocht": (150, 6, 200),
        "Nudeln gekocht": (150, 5, 200),
        "Reis gekocht": (130, 2.7, 200),
        "Quinoa gekocht": (120, 4.4, 150),
        "Couscous gekocht": (112, 3.8, 150),
        "Bulgur gekocht": (83, 3.1, 150),
    },

    "Obst": {
        "Banane": (89, 1.1, 120),
        "Apfel": (52, 0.3, 150),
        "Beeren": (50, 1, 150),
        "Erdbeeren": (32, 0.7, 150),
        "Blaubeeren": (57, 0.7, 100),
        "Orange": (47, 0.9, 150),
        "Kiwi": (61, 1.1, 100),
    },

    "Gemüse": {
        "Brokkoli": (34, 2.8, 150),
        "Spinat": (23, 2.9, 100),
        "Paprika": (31, 1, 150),
        "Karotten": (41, 0.9, 150),
        "Tomaten": (18, 0.9, 150),
        "Gurke": (15, 0.7, 150),
        "Champignons": (22, 3.1, 150),
        "Zucchini": (17, 1.2, 150),
        "Avocado": (160, 2, 100),
    },

    "Fitnessprodukte": {
        "Whey Protein": (400, 80, 30),
        "Clear Whey": (350, 80, 30),
        "Proteinriegel": (370, 30, 60),
        "Proteinshake fertig": (65, 10, 330),
        "Protein Pancakes": (220, 20, 100),
        "Protein Müsli": (380, 25, 60),
    },

    "Fertige Mahlzeiten": {
        "Pizza Margherita": (250, 11, 350),
        "Pizza Salami": (270, 12, 350),
        "Pasta Bolognese": (160, 8, 350),
        "Pasta mit Pesto": (220, 6, 300),
        "Hähnchen mit Reis": (150, 12, 350),
        "Döner mit Hähnchen": (180, 12, 350),
        "Burger": (250, 14, 250),
        "Wrap mit Hähnchen": (180, 12, 250),
        "Sushi": (150, 6, 200),
        "Kartoffeln gekocht": (77, 2, 200),
    },

    "Prepmymeal (High Protein)": {
        name: (
            calories_per_portion * 100 / portion,
            protein_per_portion * 100 / portion,
            portion
        )
        for name, (
            calories_per_portion,
            protein_per_portion,
            portion
        ) in PREPMYMEAL_HIGH_PROTEIN_RECIPES.items()
    },
}


def get_food_categories():
    return list(FOOD_DATABASE.keys())


def get_foods(category):
    return list(FOOD_DATABASE[category].keys())


def calculate_nutrition(food, amount):
    """
    Rückgabe: geschätzte Kalorien und Proteinmenge.
    """

    for category in FOOD_DATABASE.values():

        if food in category:

            calories_100g, protein_100g, _ = category[food]

            factor = amount / 100

            calories = calories_100g * factor
            protein = protein_100g * factor

            return round(calories), round(protein, 1)

    return 0, 0

def add_food(category, name, calories, protein, portion):
    if category not in FOOD_DATABASE:
        FOOD_DATABASE[category] = {}

    FOOD_DATABASE[category][name] = (
        calories,
        protein,
        portion
    )