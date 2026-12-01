# TODO CANDIDAT : viewsets/vues DRF pour :
#   - CRUD sur DocumentTemplate (limité à l'organisation de l'utilisateur connecté)
#   - Un endpoint de génération, ex: POST /api/documents/templates/<id>/generate/
#     qui reçoit les valeurs des variables et renvoie le(s) fichier(s) généré(s)
#   - Liste/historique des GeneratedDocument (avec filtres par template, par date...)
#
# Rappel sécurité : filtrez toujours les querysets sur
# `self.request.user.organization` pour respecter l'isolation multi-tenant.
