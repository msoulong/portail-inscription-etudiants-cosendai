
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def generer_email():
    return f"etudiant_{uuid4().hex}@example.com"


def test_accueil():
    reponse = client.get("/")

    assert reponse.status_code == 200
    assert reponse.json() == {
        "message": "Bienvenue sur l'API des inscriptions de l'UAC"
    }


def test_documentation():
    reponse = client.get("/docs")

    assert reponse.status_code == 200


@pytest.mark.parametrize("nom, prenom, telephone", [
    ("Kouam", "Marie", "699000001"),
    ("Landoh", "Paul", "699000002"),
    ("Mekongo", "Jean", "699000003")
])
def test_creation_plusieurs_etudiants(nom, prenom, telephone):
    donnees = {
        "nom": nom,
        "prenom": prenom,
        "email": generer_email(),
        "telephone": telephone,
        "motdepasse": "Test12345"
    }

    reponse = client.post("/etudiants", json=donnees)

    assert reponse.status_code == 200
    assert reponse.json()["message"] == "Compte créé avec succès"


def test_email_invalide():
    donnees = {
        "nom": "Kouam",
        "prenom": "Marie",
        "email": "adresse-invalide",
        "telephone": "699000001",
        "motdepasse": "Test12345"
    }

    reponse = client.post("/etudiants", json=donnees)

    assert reponse.status_code == 422


def test_mot_de_passe_manquant():
    donnees = {
        "nom": "Kouam",
        "prenom": "Marie",
        "email": generer_email(),
        "telephone": "699000001"
    }

    reponse = client.post("/etudiants", json=donnees)

    assert reponse.status_code == 422


def test_email_deja_utilise():
    donnees = {
        "nom": "Kouam",
        "prenom": "Marie",
        "email": generer_email(),
        "telephone": "699000001",
        "motdepasse": "Test12345"
    }

    premiere_reponse = client.post("/etudiants", json=donnees)
    deuxieme_reponse = client.post("/etudiants", json=donnees)

    assert premiere_reponse.status_code == 200
    assert deuxieme_reponse.status_code == 409
