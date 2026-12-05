from pathlib import Path
import joblib
import pandas as pd
FEATURES = ['day_type', 'transport_mode', 'distance_km', 'electricity_kwh', 'renewable_usage_pct', 'food_type', 'screen_time_hours', 'waste_generated_kg', 'eco_actions']

def predict(user_values, model):

    dataframe = pd.DataFrame(
        [user_values],
        columns=FEATURES
    )

    return float(model.predict(dataframe)[0])

def get_level(prediction):

    # Geçici, eğitim amaçlı eşikler.

    if prediction < 6:
        return (
            "🟢 Düşük",
            "Güzel alışkanlıklarını sürdür!"
        )

    elif prediction <= 11:
        return (
            "🟡 Orta",
            "Küçük değişikliklerle etkini azaltabilirsin."
        )

    else:
        return (
            "🔴 Yüksek",
            "Daha çevreci seçimler yapmayı deneyebilirsin."
        )

def calculate_scenarios(user_values, model):

    options = []

    if user_values["transport_mode"] == "Car":
        options.append(
            ("🚌 Otobüsle gitmek", "transport_mode", "Bus")
        )

    if user_values["transport_mode"] == "Bus":
        options.append(
            ("🚲 Bisikletle gitmek", "transport_mode", "Bike")
        )

    if user_values["renewable_usage_pct"] < 75:
        options.append(
            (
                "☀️ %75 yenilenebilir enerji",
                "renewable_usage_pct",
                75
            )
        )

    if user_values["eco_actions"] < 5:
        options.append(
            (
                "♻️ 5 çevreci davranış",
                "eco_actions",
                5
            )
        )

    if user_values["screen_time_hours"] > 2:
        options.append(
            (
                "📱 2 saat ekran süresi",
                "screen_time_hours",
                2.0
            )
        )

    original_prediction = predict(user_values, model)

    results = []

    for label, field, new_value in options:

        changed_values = user_values.copy()
        changed_values[field] = new_value

        new_prediction = predict(changed_values, model)

        results.append({
            "Senaryo": label,
            "Tahmin (kg)": new_prediction,
            "Fark (kg)": (
                original_prediction - new_prediction
            )
        })

    return results
