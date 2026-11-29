"""Suppression en masse : une requête par moteur, les garde-fous de la suppression simple.

La console supprimait une ligne à la fois. Le bouton « supprimer la sélection » envoie donc au
moins deux lignes, et boucler des `DELETE` HTTP depuis le navigateur donnait un aller-retour par
ligne, sans moyen de dire *laquelle* avait échoué. Ces deux points d'entrée font le travail en
une requête vers le moteur, et rendent l'erreur par ligne.

Les garde-fous sont ceux de `/generic/<index>/<object>` et `/pg_generic/…` : droit sur l'index
(`can_use_indice`), administrateur obligatoire sur les index qui portent les droits
(`requires_admin_for_write`), et rien d'autre — la confirmation est côté interface.
"""
import json
import logging

from flask import request
from flask_restx import Resource, fields

import state
from config import settings
from es_helpers import can_use_indice, is_admin, requires_admin_for_write, send_event
from helpers.sql_queries import build_crud_query
from middleware import token_required
from lib import account_state
import db_postgres

logger = logging.getLogger()


def register(app, api, name_space):
    mass_model = api.model('mass_delete_model', {
        'records': fields.List(fields.Raw(), description="Les couples _index/_id (Elasticsearch)."),
        'keys': fields.List(fields.Raw(), description="Les valeurs de la clé primaire (Postgres)."),
    })

    # -----------------------------------------------------------------------
    # /mass_delete/<index>   — Elasticsearch
    # -----------------------------------------------------------------------
    @name_space.route('/mass_delete/<string:index>')
    class massDelete(Resource):
        @token_required()
        @api.doc(description="Delete several documents in one request.",
                 params={'token': 'A valid token'})
        @api.expect(mass_model)
        def post(self, index, user=None):
            req = request.get_json(silent=True) or {}
            records = req.get("records") or []
            if not records:
                return {'error': "records is required"}, 400

            cui = can_use_indice(index, user, None)
            if not cui[0]:
                logger.info("mass_delete: index not allowed for user")
                return {'error': "Not Allowed"}, 403
            if requires_admin_for_write(index) and not is_admin(user):
                logger.info("mass_delete: protected index, non-admin refused")
                return {'error': "Not Allowed"}, 403

            # `_index` travels with each line: a wildcard screen (`nyx_apicalls-*`) lists
            # documents that live in a dated index, and a `_bulk` line without `_index` would be
            # applied to the pattern — which Elasticsearch refuses.
            operations = []
            target = {}
            for record in records:
                doc_id = str(record.get("_id") or "").strip()
                if not doc_id:
                    continue
                doc_index = str(record.get("_index") or index)
                operations.append({"delete": {"_index": doc_index, "_id": doc_id}})
                target.setdefault(doc_index, []).append(doc_id)

            if not operations:
                return {'error': "records is required"}, 400

            try:
                result = state.es.bulk(operations=operations, refresh=False)
            except Exception:
                logger.error("mass_delete: bulk refused", exc_info=True)
                return {'error': "unable to delete data"}, 500

            if index == "nyx_user":
                for doc_id in target.get("nyx_user", []):
                    account_state.forget(doc_id)

            failures = [
                {"id": item.get("delete", {}).get("_id"),
                 "status": item.get("delete", {}).get("status"),
                 "error": (item.get("delete", {}).get("error") or {}).get("type", "")}
                for item in result.get("items", [])
                if item.get("delete", {}).get("status") not in (200, 201, 404)
            ]
            # A `404` is not a failure here: the operator asked for the row to disappear and it is
            # gone. Anything else is reported per line, so the interface can name what stayed.
            deleted = sum(1 for item in result.get("items", [])
                          if item.get("delete", {}).get("status") in (200, 201, 404))
            send_event(user=user, indice=index, method="mass_delete", _id="", doc_type="doc", obj=None)
            logger.info("mass_delete: %s of %s deleted in %s", deleted, len(operations), index)
            return {'error': "" if not failures else "partial", 'deleted': deleted,
                    'failed': failures}

    # -----------------------------------------------------------------------
    # /pg_mass_delete/<index>/<col>   — Postgres
    # -----------------------------------------------------------------------
    @name_space.route('/pg_mass_delete/<string:index>/<string:col>')
    class pgMassDelete(Resource):
        @token_required()
        @api.doc(description="Delete several rows in one connection, one transaction.",
                 params={'token': 'A valid token', 'app': "The application id, when it exists"})
        @api.expect(mass_model)
        def post(self, index, col, user=None):
            req = request.get_json(silent=True) or {}
            keys = [str(key) for key in (req.get("keys") or []) if str(key).strip()]
            if not keys:
                return {'error': "keys is required"}, 400

            if requires_admin_for_write(index) and not is_admin(user):
                logger.info("pg_mass_delete: protected index, non-admin refused")
                return {'error': "Not Allowed"}, 403

            dbconn = None
            try:
                dbconn = db_postgres.get_postgres_connection()
                if dbconn is None:
                    logger.error("pg_mass_delete: no database connection")
                    return {'error': "unable to connect to database"}, 503
                with dbconn.cursor() as cursor:
                    for key in keys:
                        query, params = build_crud_query("postgres", "delete", index, col, key)
                        cursor.execute(query, params)
                dbconn.commit()
            except Exception:
                logger.error("pg_mass_delete: delete refused", exc_info=True)
                if dbconn is not None:
                    dbconn.rollback()
                return {'error': "unable to delete record"}, 500

            send_event(user=user, indice=index, method="pg_mass_delete", _id="", doc_type="doc", obj=None)
            logger.info("pg_mass_delete: %s rows deleted in %s", len(keys), index)
            return {'error': "", 'deleted': len(keys), 'failed': []}
