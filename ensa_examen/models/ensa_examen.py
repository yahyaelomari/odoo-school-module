# -*- coding: utf-8 -*-

from odoo import models, fields, api, exceptions

class Etudiant(models.Model):
    _name = 'ensa.etudiant'
    _description = 'Étudiant'

    name = fields.Char(string='Nom', required=True)
    prenom = fields.Char(string='Prénom', required=True)
    numero_inscription = fields.Char(string='Numéro d\'inscription', required=True, unique=True)
    semestre = fields.Selection([
        ('s1', 'Semestre 1'),
        ('s2', 'Semestre 2'),
        ('s3', 'Semestre 3'),
        ('s4', 'Semestre 4'),
        ('s5', 'Semestre 5'),
        ('s6', 'Semestre 6'),
    ], string='Semestre', required=True)

class Enseignant(models.Model):
    _name = 'ensa.enseignant'
    _description = 'Enseignant'

    name = fields.Char(string='Nom', required=True)
    prenom = fields.Char(string='Prénom', required=True)
    specialite = fields.Char(string='Spécialité')

class Module(models.Model):
    _name = 'ensa.module'
    _description = 'Module'

    name = fields.Char(string='Nom', required=True)
    filiere = fields.Char(string='Filière', required=True)

class Matiere(models.Model):
    _name = 'ensa.matiere'
    _description = 'Matière'

    name = fields.Char(string='Nom', required=True)
    module_id = fields.Many2one('ensa.module', string='Module', required=True)

class InscriptionMatiere(models.Model):
    _name = 'ensa.inscription_matiere'
    _description = 'Inscription à une matière'
    _sql_constraints = [
        ('unique_inscription', 'UNIQUE(etudiant_id, matiere_id, semestre, annee_universitaire)', 'Un étudiant ne peut être inscrit qu\'une fois à une matière dans un semestre et une année donnée.')
    ]

    etudiant_id = fields.Many2one('ensa.etudiant', string='Étudiant', required=True)
    matiere_id = fields.Many2one('ensa.matiere', string='Matière', required=True)
    semestre = fields.Selection([
        ('s1', 'Semestre 1'),
        ('s2', 'Semestre 2'),
        ('s3', 'Semestre 3'),
        ('s4', 'Semestre 4'),
        ('s5', 'Semestre 5'),
        ('s6', 'Semestre 6'),
    ], string='Semestre', required=True)
    annee_universitaire = fields.Char(string='Année universitaire', required=True)

class Salle(models.Model):
    _name = 'ensa.salle'
    _description = 'Salle'

    name = fields.Char(string='Nom', required=True)
    capacite = fields.Integer(string='Capacité', required=True)

class Examen(models.Model):
    _name = 'ensa.examen'
    _description = 'Examen'
    _sql_constraints = [
        ('unique_salle_date_heure', 'UNIQUE(salle_id, date, heure)', 'Une salle ne peut pas accueillir deux examens au même jour et à la même heure.')
    ]

    name = fields.Char(string='Identifiant', required=True)
    matiere_id = fields.Many2one('ensa.matiere', string='Matière', required=True)
    type_examen = fields.Selection([
        ('ds', 'DS'),
        ('final', 'Examen final'),
        ('rattrapage', 'Rattrapage')
    ], string='Type d\'examen', required=True)
    date = fields.Date(string='Date', required=True)
    salle_id = fields.Many2one('ensa.salle', string='Salle', required=True)
    heure = fields.Float(string='Heure', required=True)
    annee_universitaire = fields.Char(string='Année universitaire', required=True)
    enseignant_id = fields.Many2one('ensa.enseignant', string='Surveillant', required=True)
    
    result_ids = fields.One2many('ensa.resultat', 'examen_id', string='Inscriptions / Résultats')

class Resultat(models.Model):
    _name = 'ensa.resultat'
    _description = 'Résultat'
    _sql_constraints = [
        ('unique_etudiant_examen', 'UNIQUE(etudiant_id, examen_id)', 'Un étudiant ne peut avoir qu\'un seul résultat par examen.'),
        ('note_range', 'CHECK(note >= 0 AND note <= 20)', 'La note doit être comprise entre 0 et 20.')
    ]

    etudiant_id = fields.Many2one('ensa.etudiant', string='Étudiant', required=True)
    examen_id = fields.Many2one('ensa.examen', string='Examen', required=True)
    note = fields.Float(string='Note')
    mention = fields.Char(string='Mention', compute='_compute_mention', store=True)
    state = fields.Selection([
        ('draft', 'Inscrit'),
        ('done', 'Noté')
    ], string='État', default='draft', required=True)

    @api.depends('note', 'state')
    def _compute_mention(self):
        for record in self:
            if record.state != 'done':
                record.mention = False
                continue
                
            if record.note >= 10:
                record.mention = 'Admis'
            elif record.note >= 7:
                record.mention = 'Rattrapage'
            else:
                record.mention = 'Échoué'

    @api.constrains('etudiant_id', 'examen_id')
    def _check_inscription(self):
        for record in self:
            # Check if student is registered for the subject of the exam
            inscription = self.env['ensa.inscription_matiere'].search([
                ('etudiant_id', '=', record.etudiant_id.id),
                ('matiere_id', '=', record.examen_id.matiere_id.id),
                ('annee_universitaire', '=', record.examen_id.annee_universitaire)
            ])
            if not inscription:
                 raise exceptions.ValidationError("L'étudiant n'est pas inscrit à la matière de cet examen pour cette année universitaire.")
