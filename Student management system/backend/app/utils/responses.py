from flask import jsonify


def success(data, status=200):
    return jsonify({"data": data}), status
