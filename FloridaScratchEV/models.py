from app import db
from datetime import datetime
import json

class ScratchOffData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    game_id = db.Column(db.String(20), nullable=False, unique=True)
    name = db.Column(db.String(200), nullable=False)
    price = db.Column(db.Float, nullable=False)
    top_prizes_start = db.Column(db.Integer, nullable=False)
    top_prizes_remaining = db.Column(db.Integer, nullable=False)
    total_tickets_start = db.Column(db.Integer, nullable=False)
    total_tickets_remaining = db.Column(db.Integer, nullable=False)
    remaining_ratio = db.Column(db.Float, nullable=False)
    top_hit_prob = db.Column(db.Float, nullable=False)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)

class DataCache(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    raw_data = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_data(self, data):
        self.raw_data = json.dumps(data)
    
    def get_data(self):
        return json.loads(self.raw_data)
