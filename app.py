"""Flask entry point. Run locally with: python app.py"""
import os
import secrets
from functools import wraps
from pathlib import Path
from hmac import compare_digest
from flask import Flask, render_template, request, redirect, url_for, session, abort, jsonify, flash
from storage import ReportStore, LOCATIONS, CATEGORIES, NEXT_STATUS


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(SECRET_KEY=os.getenv('FACILITY_SECRET') or secrets.token_hex(32),
                      DATABASE=os.getenv('FACILITY_DB', str(Path(__file__).with_name('facility.db'))),
                      STAFF_PASSWORD=os.getenv('FACILITY_PASSWORD', 'demo1234'),
                      SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax')
    if config:
        app.config.update(config)
    store = ReportStore(app.config['DATABASE'])

    @app.context_processor
    def helpers():
        if 'csrf' not in session:
            session['csrf'] = secrets.token_hex(24)
        return {'csrf': session['csrf'], 'next_status': NEXT_STATUS}

    @app.before_request
    def check_csrf():
        if request.method == 'POST' and not compare_digest(request.form.get('csrf', ''), session.get('csrf', '!')):
            abort(400, 'Invalid form token. Reload the page and try again.')

    def staff_only(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if not session.get('staff'):
                return redirect(url_for('login'))
            return fn(*args, **kwargs)
        return wrapped

    @app.route('/', methods=['GET', 'POST'])
    def home():
        if request.method == 'POST':
            try:
                report_id = store.create(request.form.get('location',''), request.form.get('category',''), request.form.get('description',''))
                return redirect(url_for('track', id=report_id, submitted=1))
            except ValueError as exc:
                return render_template('home.html', locations=LOCATIONS, categories=CATEGORIES, error=str(exc)), 400
        return render_template('home.html', locations=LOCATIONS, categories=CATEGORIES)

    @app.get('/track')
    def track():
        report_id = request.args.get('id','').strip()
        return render_template('track.html', report=store.get(report_id) if report_id else None, searched=report_id)

    @app.route('/login', methods=['GET','POST'])
    def login():
        if request.method == 'POST':
            if request.form.get('username') == 'staff' and compare_digest(request.form.get('password','').encode(), app.config['STAFF_PASSWORD'].encode()):
                session.clear()
                session['staff'] = True
                return redirect(url_for('dashboard'))
            return render_template('login.html', error='Incorrect username or password.'), 401
        return render_template('login.html')

    @app.post('/logout')
    def logout():
        session.clear()
        return redirect(url_for('home'))

    @app.get('/dashboard')
    @staff_only
    def dashboard():
        return render_template('dashboard.html', reports=store.all())

    @app.get('/api/reports')
    @staff_only
    def reports_api():
        return jsonify(store.all())

    @app.post('/status/<report_id>')
    @staff_only
    def status(report_id):
        if not store.advance(report_id, request.form.get('expected','')):
            flash('Status could not be changed. Refresh and try again.')
        return redirect(url_for('dashboard'))

    return app


if __name__ == '__main__':
    create_app().run(host='127.0.0.1', port=5000, debug=False)
