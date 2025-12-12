from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    theme_color = db.Column(db.String(20), default='#38bdf8') # Default accent color
    background_color = db.Column(db.String(20), default='#0f172a') # Default bg color

class Quote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    customer_name = db.Column(db.String(150), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Inputs
    products_json = db.Column(db.Text, nullable=False) # JSON list of selected product keys
    discount_input = db.Column(db.Float, default=0.0)
    years_input = db.Column(db.Integer, default=1)
    
    # Calculated Outputs (Snapshot)
    total_tcv = db.Column(db.Float, nullable=False)
    breakdown_json = db.Column(db.Text, nullable=True) # JSON string for detailed breakdown

    @property
    def breakdown(self):
        import json
        if self.breakdown_json:
            return json.loads(self.breakdown_json)
        return {}
    
    @property
    def products(self):
        import json
        if self.products_json:
            return json.loads(self.products_json)
        return []
