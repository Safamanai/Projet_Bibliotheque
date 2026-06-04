import mysql.connector
from contextlib import contextmanager
from config import DB_CONFIG


@contextmanager
def db_cursor():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)
    try:
        yield cursor
        conn.commit()
    finally:
        cursor.close()
        conn.close()


# ───── LIVRES ─────
def get_all_livres():
    with db_cursor() as c:
        c.execute("SELECT * FROM livres ORDER BY id_livre DESC")
        return c.fetchall()


def get_livre_by_id(id_livre):
    with db_cursor() as c:
        c.execute("SELECT * FROM livres WHERE id_livre=%s", (id_livre,))
        return c.fetchone()


def create_livre(titre, auteur, categorie, annee, qte, statut):
    with db_cursor() as c:
        c.execute("""
            INSERT INTO livres (titre, auteur, categorie, annee_publication, quantite_disponible, statut)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (titre, auteur, categorie, annee, qte, statut))
        return c.lastrowid


def update_livre(id_livre, titre, auteur, categorie, annee, qte, statut):
    with db_cursor() as c:
        c.execute("""
            UPDATE livres
            SET titre=%s, auteur=%s, categorie=%s,
                annee_publication=%s, quantite_disponible=%s, statut=%s
            WHERE id_livre=%s
        """, (titre, auteur, categorie, annee, qte, statut, id_livre))


def delete_livre(id_livre):
    with db_cursor() as c:
        c.execute("DELETE FROM livres WHERE id_livre=%s", (id_livre,))


# ───── AUTEURS ─────
def get_all_auteurs():
    """
    Retourne chaque auteur avec ses stats et la liste de ses livres.
    """
    with db_cursor() as c:
        # Stats par auteur
        c.execute("""
            SELECT
                auteur,
                COUNT(*)                                        AS nb_livres,
                SUM(quantite_disponible)                        AS total_exemplaires,
                GROUP_CONCAT(DISTINCT categorie ORDER BY categorie SEPARATOR ',') AS categories,
                SUM(statut = 'disponible')                      AS nb_disponibles,
                SUM(statut = 'emprunté')                        AS nb_empruntes,
                SUM(statut = 'réservé')                         AS nb_reserves
            FROM livres
            GROUP BY auteur
            ORDER BY nb_livres DESC
        """)
        auteurs = c.fetchall()

        # Livres détaillés par auteur
        c.execute("""
            SELECT id_livre, titre, auteur, annee_publication, statut, categorie
            FROM livres
            ORDER BY auteur, titre
        """)
        livres = c.fetchall()

    # Grouper les livres par auteur
    livres_par_auteur = {}
    for l in livres:
        livres_par_auteur.setdefault(l["auteur"], []).append(l)

    for a in auteurs:
        a["livres"] = livres_par_auteur.get(a["auteur"], [])
        # Convertir les Decimal en int pour JSON
        a["nb_livres"]         = int(a["nb_livres"] or 0)
        a["total_exemplaires"] = int(a["total_exemplaires"] or 0)
        a["nb_disponibles"]    = int(a["nb_disponibles"] or 0)
        a["nb_empruntes"]      = int(a["nb_empruntes"] or 0)
        a["nb_reserves"]       = int(a["nb_reserves"] or 0)

    return auteurs


# ───── DASHBOARD ─────
def get_dashboard_stats():
    with db_cursor() as c:
        c.execute("SELECT COUNT(*) v FROM livres")
        total = c.fetchone()["v"]

        c.execute("SELECT COALESCE(SUM(quantite_disponible),0) v FROM livres")
        total_ex = c.fetchone()["v"]

        c.execute("SELECT COUNT(*) v FROM livres WHERE statut='disponible'")
        dispo = c.fetchone()["v"]

        c.execute("SELECT COUNT(*) v FROM livres WHERE statut='emprunté'")
        emp = c.fetchone()["v"]

        c.execute("SELECT COUNT(*) v FROM livres WHERE statut='réservé'")
        res = c.fetchone()["v"]

        c.execute("SELECT COUNT(DISTINCT auteur) v FROM livres")
        aut = c.fetchone()["v"]

    return {
        "total_livres":      int(total),
        "total_exemplaires": int(total_ex),
        "disponibles":       int(dispo),
        "empruntes":         int(emp),
        "reserves":          int(res),
        "total_auteurs":     int(aut),
    }


def get_chart_data():
    with db_cursor() as c:
        c.execute("SELECT categorie, COUNT(*) count FROM livres GROUP BY categorie ORDER BY count DESC")
        categories = c.fetchall()

        c.execute("SELECT statut, COUNT(*) count FROM livres GROUP BY statut")
        statuts = c.fetchall()

        c.execute("""
            SELECT auteur, COUNT(*) count
            FROM livres
            GROUP BY auteur
            ORDER BY count DESC
            LIMIT 5
        """)
        top_auteurs = c.fetchall()

    return {
        "categories":  [{"categorie": r["categorie"], "count": int(r["count"])} for r in categories],
        "statuts":     [{"statut":    r["statut"],    "count": int(r["count"])} for r in statuts],
        "top_auteurs": [{"auteur":    r["auteur"],    "count": int(r["count"])} for r in top_auteurs],
    }
