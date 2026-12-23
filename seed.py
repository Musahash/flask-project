"""Reset the app to the invented test accounts and permits."""
from werkzeug.security import generate_password_hash

from parkpermit import create_app
from parkpermit.database import change, lock_plate

ACCOUNTS = [
    (1, "officer@uni.test", "Barrier-Gate-2026", "officer"),
    (2, "sara@uni.test", "SpringParking1", "student"),
    (3, "omar@uni.test", "Quiet-Garage-77", "student"),
]
PERMITS = [
    (1, 2, "Toyota Corolla", "22 A 12345", "North", "2027-01-10"),
    (2, 3, "Kia Rio", "22 B 67890", "South", "2027-01-12"),
]


def fill():
    change("DELETE FROM permits")
    change("DELETE FROM people")
    for person_id, email, password, role in ACCOUNTS:
        change("INSERT INTO people (id, email, pw_hash, role) VALUES (?, ?, ?, ?)",
               (person_id, email, generate_password_hash(password), role))
    for permit_id, owner, car, plate, zone, start in PERMITS:
        change("INSERT INTO permits (id, owner_id, car, plate_enc, zone, start_date)"
               " VALUES (?, ?, ?, ?, ?, ?)",
               (permit_id, owner, car, lock_plate(plate), zone, start))


if __name__ == "__main__":
    with create_app().app_context():
        fill()
    for _, email, password, role in ACCOUNTS:
        print(f"{role:8} {email:18} {password}")
