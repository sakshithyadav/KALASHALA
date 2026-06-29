from flask import Blueprint, jsonify, request

from constants import BRANCH_CODES, CATEGORIES, GENDERS, PHASES
from models.prediction_request import PredictionRequest
from services.college_service import CollegeService

api_bp = Blueprint("api", __name__, url_prefix="/api")
college_service = CollegeService()


@api_bp.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "UP", "application": "KALASHALA"})


@api_bp.route("/branches", methods=["GET"])
def branches():
    return jsonify(BRANCH_CODES)


@api_bp.route("/categories", methods=["GET"])
def categories():
    return jsonify(CATEGORIES)


@api_bp.route("/genders", methods=["GET"])
def genders():
    return jsonify(GENDERS)


@api_bp.route("/phases", methods=["GET"])
def phases():
    return jsonify(PHASES)


@api_bp.route("/options", methods=["GET"])
def options():
    return jsonify(college_service.get_form_options())


@api_bp.route("/predict", methods=["POST"])
def predict():
    """
    REST endpoint – same role as @PostMapping("/api/predict") in Spring Boot.
    JSON body example:
    {
      "rank": 222,
      "gender": "Male",
      "category": "BC-C",
      "phase": "First Phase",
      "branches": ["CSE"]
    }
    """
    payload = request.get_json(silent=True) or {}

    try:
        rank = int(payload.get("rank", 0))
    except (TypeError, ValueError):
        rank = 0

    prediction_request = PredictionRequest(
        rank=rank,
        gender=payload.get("gender", "Male"),
        category=payload.get("category", "BC-C"),
        phase=payload.get("phase", "First Phase"),
        branches=payload.get("branches", []),
    )

    colleges, errors = college_service.predict(prediction_request)
    if errors:
        return jsonify({"success": False, "errors": errors}), 400

    return jsonify(
        {
            "success": True,
            "count": len(colleges),
            "colleges": [college.to_dict() for college in colleges],
        }
    )


@api_bp.route("/colleges", methods=["GET"])
def all_colleges():
    colleges = college_service.get_all_colleges()
    return jsonify([college.to_dict() for college in colleges])
