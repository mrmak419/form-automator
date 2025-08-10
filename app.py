from flask import Flask, render_template, request, jsonify
from automation import fill_google_form # Imports your automation function
import threading

app = Flask(__name__)

# This route displays the webpage
@app.route('/')
def index():
    return render_template('index.html')

# This route handles the automation request from the webpage
@app.route('/submit-form', methods=['POST'])
def submit_form_route():
    data = request.get_json()
    form_url = data.get('form_url')
    # --- NEW: Get the submission count from the request ---
    # We convert it to an integer and default to 1 if it's missing.
    try:
        num_submissions = int(data.get('num_submissions', 1))
    except (ValueError, TypeError):
        num_submissions = 1

    if not form_url or 'docs.google.com/forms' not in form_url:
        return jsonify({'status': 'error', 'message': 'A valid Google Form URL is required.'}), 400

    # --- UPDATED: Pass the user's chosen number to the thread ---
    thread = threading.Thread(target=fill_google_form, args=(form_url, num_submissions))
    thread.start()

    # --- UPDATED: The message now confirms the number of submissions ---
    return jsonify({
        'status': 'success',
        'message': f'Automation started! The form will be filled {num_submissions} time(s). Check your terminal for progress.'
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')