from flask import Flask, request, jsonify, session, send_from_directory
import os
from config import config
from models import db
from routes import *

def create_app(config_name='development'):
    """Application factory"""
    app = Flask(__name__)

    # Load configuration
    app.config.from_object(config[config_name])

    # Initialize database
    db.init_app(app)

    # Create database tables
    with app.app_context():
        db.create_all()

    # ===== API ROUTES =====

    # Authentication routes
    @app.route('/api/signup', methods=['POST'])
    def api_signup():
        return signup()

    @app.route('/api/login', methods=['POST'])
    def api_login():
        return login()

    @app.route('/api/logout', methods=['POST'])
    def api_logout():
        return logout()

    @app.route('/api/forgot-password', methods=['POST'])
    def api_forgot_password():
        return forgot_password()

    @app.route('/api/reset-password', methods=['POST'])
    def api_reset_password():
        return reset_password()

    @app.route('/api/me', methods=['GET'])
    def api_get_current_admin():
        return get_current_admin()

    # Opportunity routes
    @app.route('/api/opportunities', methods=['GET'])
    def api_get_opportunities():
        return get_opportunities()

    @app.route('/api/opportunities', methods=['POST'])
    def api_create_opportunity():
        return create_opportunity()

    @app.route('/api/opportunities/<int:opportunity_id>', methods=['GET'])
    def api_get_opportunity(opportunity_id):
        return get_opportunity(opportunity_id)

    @app.route('/api/opportunities/<int:opportunity_id>', methods=['PUT'])
    def api_update_opportunity(opportunity_id):
        return update_opportunity(opportunity_id)

    @app.route('/api/opportunities/<int:opportunity_id>', methods=['DELETE'])
    def api_delete_opportunity(opportunity_id):
        return delete_opportunity(opportunity_id)

    # ===== STATIC FILE SERVING =====

    @app.route('/')
    def index():
        return send_from_directory('static', 'admin.html')

    @app.route('/<path:filename>')
    def serve_static(filename):
        return send_from_directory('static', filename)

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )