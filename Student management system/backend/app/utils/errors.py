from flask import jsonify
from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import IntegrityError

from app.extensions import db


def register_error_handlers(app):
    @app.errorhandler(IntegrityError)
    def handle_integrity_error(_error):
        db.session.rollback()
        return jsonify(error={"code": "CONFLICT", "message": "This record conflicts with existing data"}), 409

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        codes = {400: "BAD_REQUEST", 404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}
        return jsonify(error={"code": codes.get(error.code, "HTTP_ERROR"),
                              "message": error.description}), error.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        db.session.rollback()
        app.logger.exception("Unexpected server error", exc_info=error)
        return jsonify(error={"code": "SERVER_ERROR",
                              "message": "An unexpected error occurred"}), 500
