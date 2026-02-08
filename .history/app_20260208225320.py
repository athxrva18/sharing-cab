from flask import Flask, jsonify, redirect, render_template, request, url_for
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


def build_employee(name, emp_id, location, lat, lng):
    try:
        lat_val = float(lat)
        lng_val = float(lng)
    except (TypeError, ValueError):
        return None, "Invalid lat/lng"

    employee = {
        "id": None,
        "name": str(name).strip(),
        "emp_id": str(emp_id).strip(),
        "location": str(location).strip(),
        "lat": lat_val,
        "lng": lng_val,
    }

    if not employee["name"] or not employee["emp_id"]:
        return None, "Name and Emp ID are required"

    return employee, None


@app.get("/")
def index():
    groups = build_groups(employees)
    return render_template("index.html", employees=employees, groups=groups, message=None)


@app.post("/add")
def add_employee_form():
    global next_id
    employee, error = build_employee(
        request.form.get("name"),
        request.form.get("emp_id"),
        request.form.get("location"),
        request.form.get("lat"),
        request.form.get("lng"),
    )
    if error:
        groups = build_groups(employees)
        return render_template("index.html", employees=employees, groups=groups, message=error), 400

    employee["id"] = next_id
    next_id += 1
    employees.append(employee)
    return redirect(url_for("index"))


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

    employee, error = build_employee(
        data.get("name"),
        data.get("emp_id"),
        data.get("location"),
        data.get("lat"),
        data.get("lng"),
    )
    if error:
        return jsonify({"error": error}), 400

    employee["id"] = next_id

    next_id += 1
    employees.append(employee)
    return jsonify({"employee": employee}), 201


@app.get("/api/groups")
def get_groups():
    groups = build_groups(employees)
    return jsonify({"groups": groups, "size": 3})


if __name__ == "__main__":
    app.run(debug=True)
