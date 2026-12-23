# Yamie Pastabar - stap 1
# Menu bekijken en inloggen met verschillende rollen.

import sqlite3
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = "yamie-stageopdracht"

DATABASE = "yamie.db"


def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


def maak_database():
    db = get_db()

    db.execute("""
        CREATE TABLE IF NOT EXISTS gebruikers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            naam TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            wachtwoord TEXT NOT NULL,
            rol TEXT NOT NULL
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS groepen (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            naam TEXT NOT NULL UNIQUE
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS gerechten (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            groep_id INTEGER NOT NULL,
            naam TEXT NOT NULL,
            beschrijving TEXT,
            prijs_cent INTEGER NOT NULL,
            afbeelding TEXT NOT NULL,
            actief INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (groep_id) REFERENCES groepen(id)
        )
    """)

    # Alleen voorbeelddata toevoegen als de database nog leeg is.
    aantal_gebruikers = db.execute(
        "SELECT COUNT(*) FROM gebruikers"
    ).fetchone()[0]

    if aantal_gebruikers == 0:
        db.execute(
            "INSERT INTO gebruikers (naam, email, wachtwoord, rol) VALUES (?, ?, ?, ?)",
            (
                "Eigenaar Yamie",
                "eigenaar@yamie.test",
                generate_password_hash("Eigenaar123!"),
                "eigenaar",
            ),
        )

        db.execute("INSERT INTO groepen (naam) VALUES ('Pasta')")
        db.execute("INSERT INTO groepen (naam) VALUES ('Drinken')")

        pasta_id = db.execute(
            "SELECT id FROM groepen WHERE naam = 'Pasta'"
        ).fetchone()[0]
        drinken_id = db.execute(
            "SELECT id FROM groepen WHERE naam = 'Drinken'"
        ).fetchone()[0]

        gerechten = [
            (pasta_id, "Pasta Carbonara", "Romige pasta met ei en kaas", 1250, "/static/pasta.svg"),
            (pasta_id, "Pasta Pesto", "Pasta met pesto en tomaat", 1150, "/static/pasta.svg"),
            (drinken_id, "Citroenlimonade", "Frisse limonade met munt", 450, "/static/drinken.svg"),
            (drinken_id, "Sinaasappelsap", "Vers geperst sap", 500, "/static/drinken.svg"),
        ]

        db.executemany(
            """
            INSERT INTO gerechten
            (groep_id, naam, beschrijving, prijs_cent, afbeelding)
            VALUES (?, ?, ?, ?, ?)
            """,
            gerechten,
        )

    db.commit()
    db.close()


def huidige_gebruiker():
    if "gebruiker_id" not in session:
        return None

    db = get_db()
    gebruiker = db.execute(
        "SELECT * FROM gebruikers WHERE id = ?",
        (session["gebruiker_id"],),
    ).fetchone()
    db.close()
    return gebruiker


def alleen_rol(rol):
    # Deze controle zorgt dat bijvoorbeeld een klant niet naar
    # het eigenaarsscherm kan door zelf de URL in te typen.
    def decorator(functie):
        @wraps(functie)
        def wrapper(*args, **kwargs):
            gebruiker = huidige_gebruiker()

            if gebruiker is None:
                return redirect(url_for("inloggen"))

            if gebruiker["rol"] != rol:
                return render_template(
                    "melding.html",
                    titel="Hier mag je niet komen",
                    tekst="Dit scherm hoort bij een andere rol.",
                ), 403

            return functie(*args, **kwargs)

        return wrapper

    return decorator


def prijs_naar_cent(prijs):
    # 12,50 wordt 1250 cent. Zo blijft een prijs exact.
    prijs = prijs.replace("€", "").replace(",", ".").strip()
    return round(float(prijs) * 100)


@app.context_processor
def stuur_gebruiker_naar_pagina():
    return {"gebruiker": huidige_gebruiker()}


@app.route("/")
def menu():
    db = get_db()
    groepen = db.execute("SELECT * FROM groepen ORDER BY id").fetchall()
    gerechten = db.execute(
        "SELECT * FROM gerechten WHERE actief = 1 ORDER BY naam"
    ).fetchall()
    db.close()

    return render_template("menu.html", groepen=groepen, gerechten=gerechten)


@app.route("/registreren", methods=["GET", "POST"])
def registreren():
    if request.method == "POST":
        naam = request.form["naam"].strip()
        email = request.form["email"].strip().lower()
        wachtwoord = request.form["wachtwoord"]

        if len(naam) < 2 or "@" not in email or len(wachtwoord) < 8:
            flash("Vul je naam, e-mailadres en een wachtwoord van minimaal 8 tekens in.")
            return render_template("registreren.html")

        db = get_db()
        try:
            cursor = db.execute(
                "INSERT INTO gebruikers (naam, email, wachtwoord, rol) VALUES (?, ?, ?, 'klant')",
                (naam, email, generate_password_hash(wachtwoord)),
            )
            db.commit()
        except sqlite3.IntegrityError:
            db.close()
            flash("Er bestaat al een account met dit e-mailadres.")
            return render_template("registreren.html")

        session["gebruiker_id"] = cursor.lastrowid
        db.close()
        return redirect(url_for("klant"))

    return render_template("registreren.html")


@app.route("/inloggen", methods=["GET", "POST"])
def inloggen():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        wachtwoord = request.form["wachtwoord"]

        db = get_db()
        gebruiker = db.execute(
            "SELECT * FROM gebruikers WHERE email = ?",
            (email,),
        ).fetchone()
        db.close()

        if gebruiker is None or not check_password_hash(
            gebruiker["wachtwoord"], wachtwoord
        ):
            flash("E-mailadres of wachtwoord klopt niet.")
            return render_template("inloggen.html")

        session["gebruiker_id"] = gebruiker["id"]

        if gebruiker["rol"] == "eigenaar":
            return redirect(url_for("eigenaar"))
        if gebruiker["rol"] == "keuken":
            return redirect(url_for("keuken"))
        if gebruiker["rol"] == "bezorger":
            return redirect(url_for("bezorger"))

        return redirect(url_for("klant"))

    return render_template("inloggen.html")


@app.route("/uitloggen", methods=["POST"])
def uitloggen():
    session.clear()
    return redirect(url_for("menu"))


@app.route("/klant")
@alleen_rol("klant")
def klant():
    return render_template("klant.html")


@app.route("/keuken")
@alleen_rol("keuken")
def keuken():
    return render_template("medewerker.html", rol="keuken")


@app.route("/bezorger")
@alleen_rol("bezorger")
def bezorger():
    return render_template("medewerker.html", rol="bezorger")


@app.route("/eigenaar")
@alleen_rol("eigenaar")
def eigenaar():
    db = get_db()
    groepen = db.execute("SELECT * FROM groepen ORDER BY id").fetchall()
    gerechten = db.execute("""
        SELECT gerechten.*, groepen.naam AS groep_naam
        FROM gerechten
        JOIN groepen ON groepen.id = gerechten.groep_id
        ORDER BY groepen.id, gerechten.naam
    """).fetchall()
    medewerkers = db.execute("""
        SELECT * FROM gebruikers
        WHERE rol IN ('keuken', 'bezorger')
        ORDER BY rol, naam
    """).fetchall()
    db.close()

    return render_template(
        "eigenaar.html",
        groepen=groepen,
        gerechten=gerechten,
        medewerkers=medewerkers,
    )


@app.route("/eigenaar/gerecht", methods=["POST"])
@alleen_rol("eigenaar")
def gerecht_opslaan():
    gerecht_id = request.form.get("id")
    naam = request.form["naam"].strip()
    beschrijving = request.form["beschrijving"].strip()
    groep_id = request.form["groep_id"]
    afbeelding = request.form["afbeelding"]

    try:
        prijs_cent = prijs_naar_cent(request.form["prijs"])
    except ValueError:
        flash("Vul een goede prijs in, bijvoorbeeld 12,50.")
        return redirect(url_for("eigenaar"))

    if len(naam) < 2:
        flash("Vul een naam voor het gerecht in.")
        return redirect(url_for("eigenaar"))

    db = get_db()

    if gerecht_id:
        db.execute("""
            UPDATE gerechten
            SET groep_id = ?, naam = ?, beschrijving = ?,
                prijs_cent = ?, afbeelding = ?
            WHERE id = ?
        """, (groep_id, naam, beschrijving, prijs_cent, afbeelding, gerecht_id))
        flash("Gerecht aangepast.")
    else:
        db.execute("""
            INSERT INTO gerechten
            (groep_id, naam, beschrijving, prijs_cent, afbeelding)
            VALUES (?, ?, ?, ?, ?)
        """, (groep_id, naam, beschrijving, prijs_cent, afbeelding))
        flash("Nieuw gerecht toegevoegd.")

    db.commit()
    db.close()
    return redirect(url_for("eigenaar"))


@app.route("/eigenaar/gerecht/status", methods=["POST"])
@alleen_rol("eigenaar")
def gerecht_status():
    gerecht_id = request.form["id"]

    db = get_db()
    db.execute("""
        UPDATE gerechten
        SET actief = CASE WHEN actief = 1 THEN 0 ELSE 1 END
        WHERE id = ?
    """, (gerecht_id,))
    db.commit()
    db.close()

    flash("Status van het gerecht is aangepast.")
    return redirect(url_for("eigenaar"))


@app.route("/eigenaar/medewerker", methods=["POST"])
@alleen_rol("eigenaar")
def medewerker_maken():
    naam = request.form["naam"].strip()
    email = request.form["email"].strip().lower()
    wachtwoord = request.form["wachtwoord"]
    rol = request.form["rol"]

    if rol not in ["keuken", "bezorger"] or len(wachtwoord) < 8:
        flash("Kies keuken of bezorger en gebruik minimaal 8 tekens voor het wachtwoord.")
        return redirect(url_for("eigenaar"))

    db = get_db()
    try:
        db.execute(
            "INSERT INTO gebruikers (naam, email, wachtwoord, rol) VALUES (?, ?, ?, ?)",
            (naam, email, generate_password_hash(wachtwoord), rol),
        )
        db.commit()
        flash("Medewerkeraccount gemaakt.")
    except sqlite3.IntegrityError:
        flash("Er bestaat al een account met dit e-mailadres.")

    db.close()
    return redirect(url_for("eigenaar"))


if __name__ == "__main__":
    maak_database()
    app.run(debug=True)
