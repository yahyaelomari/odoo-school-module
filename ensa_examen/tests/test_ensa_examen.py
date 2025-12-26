# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError, UserError

class TestEnsaExamen(TransactionCase):

    def setUp(self):
        super(TestEnsaExamen, self).setUp()
        # Création des données de test
        self.etudiant = self.env['ensa.etudiant'].create({
            'name': 'Doe',
            'prenom': 'John',
            'numero_inscription': '12345',
            'semestre': 's1'
        })
        self.enseignant = self.env['ensa.enseignant'].create({
            'name': 'Smith',
            'prenom': 'Jane',
            'specialite': 'Informatique'
        })
        self.module = self.env['ensa.module'].create({
            'name': 'Informatique',
            'filiere': 'Génie Informatique'
        })
        self.matiere = self.env['ensa.matiere'].create({
            'name': 'Base de données',
            'module_id': self.module.id
        })
        self.salle = self.env['ensa.salle'].create({
            'name': 'Salle 1',
            'capacite': 30
        })
        self.examen = self.env['ensa.examen'].create({
            'name': 'Examen BD',
            'matiere_id': self.matiere.id,
            'type_examen': 'ds',
            'date': '2024-01-01',
            'salle_id': self.salle.id,
            'heure': 9.0,
            'annee_universitaire': '2023-2024',
            'enseignant_id': self.enseignant.id
        })

    def test_inscription_matiere(self):
        # Test d'inscription d'un étudiant à une matière
        inscription = self.env['ensa.inscription_matiere'].create({
            'etudiant_id': self.etudiant.id,
            'matiere_id': self.matiere.id,
            'semestre': 's1',
            'annee_universitaire': '2023-2024'
        })
        self.assertTrue(inscription, "L'inscription a été créée avec succès")

    def test_contrainte_unique_inscription(self):
        # Test de la contrainte d'unicité sur l'inscription à une matière
        self.env['ensa.inscription_matiere'].create({
            'etudiant_id': self.etudiant.id,
            'matiere_id': self.matiere.id,
            'semestre': 's1',
            'annee_universitaire': '2023-2024'
        })
        with self.assertRaises(Exception): # Odoo raises IntegrityError which is wrapped or can be caught as Exception in tests sometimes, but usually psycopg2.IntegrityError
            self.env['ensa.inscription_matiere'].create({
                'etudiant_id': self.etudiant.id,
                'matiere_id': self.matiere.id,
                'semestre': 's1',
                'annee_universitaire': '2023-2024'
            })

    def test_contrainte_salle_date_heure(self):
        # Test de la contrainte d'unicité sur la salle, date et heure
        with self.assertRaises(Exception):
            self.env['ensa.examen'].create({
                'name': 'Examen BD2',
                'matiere_id': self.matiere.id,
                'type_examen': 'final',
                'date': '2024-01-01',
                'salle_id': self.salle.id,
                'heure': 9.0,
                'annee_universitaire': '2023-2024',
                'enseignant_id': self.enseignant.id
            })

    def test_note_range(self):
        # Test de la contrainte de la note entre 0 et 20
        with self.assertRaises(Exception):
            self.env['ensa.resultat'].create({
                'etudiant_id': self.etudiant.id,
                'examen_id': self.examen.id,
                'note': 25  # Note invalide
            })

    def test_calcul_mention(self):
        # Test du calcul automatique de la mention
        # First register the student
        self.env['ensa.inscription_matiere'].create({
            'etudiant_id': self.etudiant.id,
            'matiere_id': self.matiere.id,
            'semestre': 's1',
            'annee_universitaire': '2023-2024'
        })

        resultat = self.env['ensa.resultat'].create({
            'etudiant_id': self.etudiant.id,
            'examen_id': self.examen.id,
            'note': 15
        })
        self.assertEqual(resultat.mention, 'Admis', "La mention devrait être 'Admis' pour une note de 15")
        
        # Create another result (need another exam or student to avoid unique constraint, let's use another student)
        etudiant2 = self.env['ensa.etudiant'].create({
            'name': 'Smith',
            'prenom': 'John',
            'numero_inscription': '54321',
            'semestre': 's1'
        })
        self.env['ensa.inscription_matiere'].create({
            'etudiant_id': etudiant2.id,
            'matiere_id': self.matiere.id,
            'semestre': 's1',
            'annee_universitaire': '2023-2024'
        })
        
        resultat2 = self.env['ensa.resultat'].create({
            'etudiant_id': etudiant2.id,
            'examen_id': self.examen.id,
            'note': 8
        })
        self.assertEqual(resultat2.mention, 'Échoué', "La mention devrait être 'Échoué' pour une note de 8")

    def test_check_inscription_constraint(self):
        # Test that we cannot create a result if student is not registered
        # Student is NOT registered in setUp
        with self.assertRaises(ValidationError):
             self.env['ensa.resultat'].create({
                'etudiant_id': self.etudiant.id,
                'examen_id': self.examen.id,
                'note': 15
            })
