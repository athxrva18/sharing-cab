from flask import Flask, jsonify, render_template, request
import math

app = Flask(__name__)

# In-memory storage
employees = []
next_id = 1


def haversine_km(lat1, lon1, lat2, lon2):
    # Returns distance in kilometers
    r = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return r * c


def build_groups(items):
    remaining = items[:]
    groups = []

    while remaining:
        seed = remaining.pop(0)
        if not remaining:
            groups.append([seed])
            break

        # Find two nearest neighbors to seed
        distances = []
        for idx, emp in enumerate(remaining):
            dist = haversine_km(seed["lat"], seed["lng"], emp["lat"], emp["lng"])
            distances.append((dist, idx))
        distances.sort(key=lambda x: x[0])

        selected = [seed]
        take_count = min(2, len(distances))
        # Pop nearest employees in reverse index order to avoid index shifts
        picked_indices = sorted([distances[i][1] for i in range(take_count)], reverse=True)
        for idx in picked_indices:
            selected.append(remaining.pop(idx))

        groups.append(selected)

    return groups


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/api/employees")
def list_employees():
    return jsonify({"employees": employees})


@app.post("/api/employees")
def add_employee():
    global next_id
    data = request.get_json(silent=True) or {}

    required = ["name", "emp_id", "location", "lat", "lng"]
    missing = [key for key in required if key not in data]
    if missing:
        return jsonify({"error": "Missing fields", "missing": missing}), 400

    try:
        lat = float(data["lat"])
        lng = float(data["lng"])
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid lat/lng"}), 400

    employee = {
        "id": next_id,
        "name": str(data["name"]).strip(),
        "emp_id": str(data["emp_id"]).strip(),
        "location": str(data["location"]).strip(),
        "lat": lat,
        "lng": lng,
    }

    if not employee["name"] or not employee["emp_id"]:
        return jsonify({"error": "Name and Emp ID are required"}), 400

    next_id += 1
    employees.append(employee)
    return jsonify({"employee": employee}), 201


@app.get("/api/groups")
def get_groups():
    groups = build_groups(employees)
    return jsonify({"groups": groups, "size": 3})


if __name__ == "__main__":
    app.run(debug=True)
