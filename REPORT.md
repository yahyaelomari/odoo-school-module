# Rapport TP Odoo - Module ENSA-Examen

## 1. Modèle Conceptuel (MCD)

Voici le diagramme du modèle conceptuel de données enrichi, incluant toutes les entités, relations et cardinalités.

```mermaid
erDiagram
    ETUDIANT ||--o{ INSCRIPTION_MATIERE : "s'inscrit"
    ETUDIANT ||--o{ RESULTAT : "obtient"
    MATIERE ||--o{ INSCRIPTION_MATIERE : "concerne"
    MODULE ||--o{ MATIERE : "contient"
    MATIERE ||--o{ EXAMEN : "a"
    ENSEIGNANT ||--o{ EXAMEN : "surveille"
    SALLE ||--o{ EXAMEN : "accueille"
    EXAMEN ||--o{ RESULTAT : "génère"

    ETUDIANT {
        string identifiant
        string nom
        string prenom
        string numero_inscription
        string semestre
    }
    ENSEIGNANT {
        string identifiant
        string nom
        string prenom
        string specialite
    }
    MODULE {
        string identifiant
        string nom
        string filiere
    }
    MATIERE {
        string identifiant
        string nom
        int id_module
    }
    SALLE {
        string identifiant
        string nom
        int capacite
    }
    INSCRIPTION_MATIERE {
        int id_etudiant
        int id_matiere
        string semestre
        string annee_universitaire
    }
    EXAMEN {
        string identifiant
        int id_matiere
        string type_examen
        date date
        float heure
        int id_salle
        int id_enseignant
        string annee_universitaire
    }
    RESULTAT {
        string identifiant
        int id_etudiant
        int id_examen
        float note
        string mention
        string etat
    }
```

## 2. Explications des Scénarios de Test

Voici les détails des tests unitaires implémentés pour valider les règles de gestion.

### 2.1. Inscription d'un étudiant (`test_inscription_matiere` & `test_check_inscription_constraint`)
*   **Objectif** : Vérifier qu'un étudiant ne peut pas obtenir de résultat à un examen (et donc s'y inscrire) s'il n'est pas préalablement inscrit administrativement à la matière concernée.
*   **Scénario** :
    1.  Tenter de créer un Résultat pour un étudiant et un examen donné.
    2.  Vérifier que le système lève une erreur de validation (`ValidationError`) si l'étudiant n'a pas d'enregistrement dans `ensa.inscription_matiere` pour cette matière et cette année.
*   **Résultat Attendu** : Le système bloque la création du résultat si l'inscription matière est manquante.

### 2.2. Gestion des Salles (`test_contrainte_salle_date_heure`)
*   **Objectif** : Garantir qu'une salle n'est pas utilisée par deux examens simultanément.
*   **Scénario** :
    1.  Créer un premier examen dans la "Salle 1" le "01/01/2024" à "09:00".
    2.  Tenter de créer un second examen dans la *même* salle, à la *même* date et à la *même* heure.
*   **Résultat Attendu** : Le système lève une erreur d'intégrité (Contrainte SQL Unique) et empêche la création du second examen.

### 2.3. Saisie des Notes et Mentions (`test_calcul_mention` & `test_note_range`)
*   **Objectif** : Vérifier la validité des notes et le calcul automatique des mentions.
*   **Scénario A (Validité)** :
    1.  Tenter de saisir une note de 25/20.
    2.  **Résultat Attendu** : Le système bloque l'enregistrement (Contrainte SQL Check).
*   **Scénario B (Calcul Mention)** :
    1.  Saisir une note de 15/20 -> Vérifier que la mention est "Admis".
    2.  Saisir une note de 8/20 -> Vérifier que la mention est "Rattrapage".
    3.  Saisir une note de 4/20 -> Vérifier que la mention est "Échoué".
