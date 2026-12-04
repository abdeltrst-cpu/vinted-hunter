
import sqlite3

def connecter():
    return sqlite3.connect("vinted_hunter.db")

def creer_tables():
    conn = connecter()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS annonces (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prix_achat REAL NOT NULL,
            prix_revente REAL NOT NULL,
            frais REAL DEFAULT 0,
            benefice REAL NOT NULL,
            lien TEXT,
            date_ajout TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

def ajouter_annonce(nom, achat, revente, frais, lien=""):
    benefice = revente - achat - frais

    conn = connecter()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO annonces
        (nom, prix_achat, prix_revente, frais, benefice, lien)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (nom, achat, revente, frais, benefice, lien))

    conn.commit()
    conn.close()

    print(f"Annonce enregistrée ! Bénéfice : {benefice:.2f} €")

def recuperer_annonces():
    conn = connecter()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM annonces
        ORDER BY date_ajout DESC
    """)

    annonces = cursor.fetchall()
    conn.close()
    return annonces

def statistiques():
    conn = connecter()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*),
            COALESCE(SUM(benefice), 0),
            COALESCE(AVG(benefice), 0),
            COALESCE(MAX(benefice), 0)
        FROM annonces
    """)

    resultats = cursor.fetchone()
    conn.close()

    return resultats

if __name__ == "__main__":
    creer_tables()
    print("VINTED HUNTER : BASE DE DONNÉES PRÊTE !")
