from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(300), nullable=False)
    category = db.Column(db.String(50), nullable=False)

    image = db.Column(db.String(300), nullable=True)
    description = db.Column(db.Text, nullable=False)

    contents = db.Column(db.Text, nullable=True)
    fees = db.Column(db.Text, nullable=True)

    display_order = db.Column(db.Integer, default=0)