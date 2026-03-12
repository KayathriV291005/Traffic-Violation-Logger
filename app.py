from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import qrcode
import os
from datetime import datetime

app = Flask(__name__)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///traffic.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Ensure QR folder exists
if not os.path.exists('static/qrcodes'):
    os.makedirs('static/qrcodes')

# Database Model
class Violation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vehicle_number = db.Column(db.String(20), nullable=False)
    violation_type = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    date = db.Column(db.String(20), nullable=False)
    fine_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="Unpaid")

# Create database
with app.app_context():
    db.create_all()

# Home
@app.route('/')
def index():
    violations = Violation.query.all()
    return render_template('index.html', violations=violations)

# Add violation
@app.route('/add', methods=['GET', 'POST'])
def add_violation():
    if request.method == 'POST':
        vehicle_number = request.form['vehicle_number']
        violation_type = request.form['violation_type']
        location = request.form['location']
        date = request.form['date']
        fine_amount = request.form['fine_amount']

        new_violation = Violation(
            vehicle_number=vehicle_number,
            violation_type=violation_type,
            location=location,
            date=date,
            fine_amount=fine_amount
        )

        db.session.add(new_violation)
        db.session.commit()

        # Generate QR code
        qr_url = url_for('public_status', id=new_violation.id, _external=True)
        img = qrcode.make(qr_url)
        img.save(f'static/qrcodes/{new_violation.id}.png')

        return redirect(url_for('index'))

    return render_template('add.html')

# Search by vehicle number
@app.route('/search', methods=['GET', 'POST'])
def search():
    violations = []
    if request.method == 'POST':
        vehicle_number = request.form['vehicle_number']
        violations = Violation.query.filter_by(vehicle_number=vehicle_number).all()
    return render_template('search.html', violations=violations)

# Update status
@app.route('/pay/<int:id>')
def mark_paid(id):
    violation = Violation.query.get_or_404(id)
    violation.status = "Paid"
    db.session.commit()
    return redirect(url_for('index'))

# Public QR status page
@app.route('/status/<int:id>')
def public_status(id):
    violation = Violation.query.get_or_404(id)
    return render_template('public_status.html', violation=violation)

if __name__ == '__main__':
    app.run(debug=True)