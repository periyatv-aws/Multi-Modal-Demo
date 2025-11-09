from flask import Flask

def create_app():
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object('flask_app.config.Config')
    
    # Register routes
    from flask_app import routes
    app.register_blueprint(routes.bp)
    
    return app