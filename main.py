from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
import pymysql
from fastapi import Form, File, UploadFile
from pathlib import Path
from uuid import uuid4



app = FastAPI(
    title="API des inscriptions UAC",
    description="Backend de gestion des inscriptions des étudiants",
    version="1.0.0"
)

# Autoriser la communication avec le frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Données reçues pour la création de compte
class EtudiantCreate(BaseModel):
    nom: str
    prenom: str
    email: EmailStr
    telephone: str | None = None
    motdepasse: str


# Données reçues pour la connexion
class ConnexionEtudiant(BaseModel):
    email: EmailStr
    motdepasse: str




import os

def get_connection():
    connection = pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "portail_inscription_uac"),
        port=int(os.getenv("DB_PORT", "3306")),
        cursorclass=pymysql.cursors.DictCursor
    )

    return connection





def get_connection1():
    connection = pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="portail_inscription_uac",
        port=3306,
        cursorclass=pymysql.cursors.DictCursor
    )

    return connection


@app.get("/test-database")
def test_database():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT DATABASE() AS nom_base")
            resultat = cursor.fetchone()

        return {
            "message": "Connexion à MySQL réussie",
            "base": resultat["nom_base"]
        }

    finally:
        connection.close()


@app.get("/")
def accueil():
    return {
        "message": "Bienvenue sur l'API des inscriptions de l'UAC"
    }


# CREATION DE COMPTE
@app.post("/etudiants")
def creer_etudiant(etudiant: EtudiantCreate):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            sql = """
            INSERT INTO etudiants
            (nom, prenom, email, telephone, motdepasse_hash)
            VALUES (%s, %s, %s, %s, %s)
            """

            cursor.execute(sql, (
                etudiant.nom,
                etudiant.prenom,
                etudiant.email,
                etudiant.telephone,
                etudiant.motdepasse
            ))

        connection.commit()

        return {"message": "Compte créé avec succès"}

    except pymysql.err.IntegrityError:
        connection.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cette adresse e-mail est déjà utilisée."
        )

    finally:
        connection.close()


# CONNEXION
@app.post("/connexion")
def connexion(etudiant: ConnexionEtudiant):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, nom, prenom, email, motdepasse_hash
                FROM etudiants
                WHERE email = %s
                """,
                (etudiant.email,)
            )

            utilisateur = cursor.fetchone()

        if not utilisateur or utilisateur["motdepasse_hash"] != etudiant.motdepasse:
            raise HTTPException(
                status_code=401,
                detail="Adresse e-mail ou mot de passe incorrect."
            )

        return {
            "message": "Connexion réussie",
            "etudiant": {
                "id": utilisateur["id"],
                "nom": utilisateur["nom"],
                "prenom": utilisateur["prenom"],
                "email": utilisateur["email"]
            }
        }

    finally:
        connection.close()


# DOSSIER DE STOCKAGE DES DOCUMENTS
DOSSIER_UPLOADS = Path(__file__).resolve().parent.parent / "uploads"
DOSSIER_UPLOADS.mkdir(parents=True, exist_ok=True)


# ENREGISTREMENT D'UNE INSCRIPTION
@app.post("/inscriptions")
async def creer_inscription(
    etudiant_id: int = Form(...),
    filiere: str = Form(...),
    niveau: str = Form(...),
    annee_academique: str = Form(...),
    fichiers: list[UploadFile] = File(...)
):

    connection = get_connection()
    fichiers_enregistres = []

    try:
        # Vérifier que l'étudiant existe
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM etudiants WHERE id = %s",
                (etudiant_id,)
            )

            etudiant = cursor.fetchone()

            if not etudiant:
                raise HTTPException(
                    status_code=404,
                    detail="Étudiant introuvable."
                )

            # Enregistrer l'inscription
            cursor.execute(
                """
                INSERT INTO inscriptions
                (etudiant_id, filiere, niveau, annee_academique)
                VALUES (%s, %s, %s, %s)
                """,
                (etudiant_id, filiere, niveau, annee_academique)
            )

            inscription_id = cursor.lastrowid

            # Enregistrer les documents
            for fichier in fichiers:

                extension = Path(fichier.filename or "").suffix.lower()

                if extension not in [".pdf", ".jpg", ".jpeg", ".png"]:
                    raise HTTPException(
                        status_code=400,
                        detail="Format de fichier non autorisé."
                    )

                contenu = await fichier.read(5 * 1024 * 1024 + 1)

                if len(contenu) > 5 * 1024 * 1024:
                    raise HTTPException(
                        status_code=400,
                        detail="Chaque fichier doit faire 5 Mo maximum."
                    )

                nom_unique = str(uuid4()) + extension
                chemin = DOSSIER_UPLOADS / nom_unique

                with open(chemin, "wb") as document:
                    document.write(contenu)

                fichiers_enregistres.append(chemin)

                cursor.execute(
                    """
                    INSERT INTO dossiers
                    (inscription_id, nom_fichier, chemin_fichier)
                    VALUES (%s, %s, %s)
                    """,
                    (
                        inscription_id,
                        fichier.filename,
                        str(chemin)
                    )
                )

        connection.commit()

        return {
            "message": "Inscription enregistrée avec succès.",
            "inscription_id": inscription_id,
            "nombre_documents": len(fichiers_enregistres)
        }

    except HTTPException:
        connection.rollback()

        for chemin in fichiers_enregistres:
            if chemin.exists():
                chemin.unlink()

        raise

    except Exception:
        connection.rollback()

        for chemin in fichiers_enregistres:
            if chemin.exists():
                chemin.unlink()

        raise HTTPException(
            status_code=500,
            detail="Une erreur est survenue lors de l'inscription."
        )

    finally:
        connection.close()
