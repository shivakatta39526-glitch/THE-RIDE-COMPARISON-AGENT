from flask import Flask, render_template, request, redirect
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import folium
import os
import random

app = Flask(__name__)

geolocator = Nominatim(user_agent="ride_app", timeout=10)

# 🔥 MANUAL LOCATIONS (VERY IMPORTANT)
manual_locations = {
    "kbn college": (16.5062, 80.6480),
    "benz circle": (16.5065, 80.6480),
    "auto nagar": (16.5140, 80.6840),
    "mg road": (16.5060, 80.6400),
    "governorpet": (16.5145, 80.6290),
    "kanuru": (16.4970, 80.6670)
}

# 🧠 SMART LOCATION FUNCTION
def get_location(place):
    place_lower = place.lower().strip()

    # 1️⃣ Check manual locations
    if place_lower in manual_locations:
        lat, lon = manual_locations[place_lower]
        return type("Location", (), {"latitude": lat, "longitude": lon})

    # 2️⃣ Try geopy
    location = geolocator.geocode(place)

    # 3️⃣ Try with Vijayawada
    if not location:
        location = geolocator.geocode(place + ", Vijayawada")

    # 4️⃣ Try full address
    if not location:
        location = geolocator.geocode(place + ", Andhra Pradesh, India")

    return location


# 🟢 HOME
@app.route("/")
def home():
    return render_template("home.html")


# 🟢 RESULT
@app.route("/result", methods=["GET", "POST"])
def result():

    if request.method == "POST":
        pickup = request.form["pickup"]
        drop = request.form["drop"]

        pickup_location = get_location(pickup)
        drop_location = get_location(drop)

        # ❌ STILL NOT FOUND
        if not pickup_location or not drop_location:
            return render_template(
                "result.html",
                pickup=pickup,
                drop=drop,
                distance=0,
                rides={"Rapido": 0, "Ola": 0, "Uber": 0},
                best="No Result",
                suggestion="⚠️ Try known places like Benz Circle, MG Road, Auto Nagar"
            )

        pickup_coords = (pickup_location.latitude, pickup_location.longitude)
        drop_coords = (drop_location.latitude, drop_location.longitude)

        # 📏 DISTANCE
        distance = geodesic(pickup_coords, drop_coords).km

        # 💰 PRICING
        rides = {
            "Rapido": int(30 + distance * random.randint(7, 10)),
            "Ola": int(40 + distance * random.randint(8, 12)),
            "Uber": int(45 + distance * random.randint(8, 11))
        }

        best = min(rides, key=rides.get)

        if best == "Rapido":
            suggestion = "Best for budget rides."
        elif best == "Ola":
            suggestion = "Balanced price and comfort."
        else:
            suggestion = "Best for long distance."

        # 🗺️ MAP
        m = folium.Map(location=pickup_coords, zoom_start=13)

        folium.Marker(pickup_coords, popup="Pickup", icon=folium.Icon(color="green")).add_to(m)
        folium.Marker(drop_coords, popup="Drop", icon=folium.Icon(color="red")).add_to(m)

        folium.PolyLine([pickup_coords, drop_coords], color="blue", weight=5).add_to(m)

        map_path = os.path.join("templates", "map.html")

        if os.path.exists(map_path):
            os.remove(map_path)

        m.save(map_path)

        return render_template(
            "result.html",
            pickup=pickup,
            drop=drop,
            distance=round(distance, 2),
            rides=rides,
            best=best,
            suggestion=suggestion
        )

    return redirect("/")


@app.route("/map")
def map_view():
    return render_template("map.html")


if __name__ == "__main__":
    app.run(debug=True)