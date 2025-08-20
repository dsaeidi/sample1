import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, flash
import pandas as pd
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'xls', 'xlsx', 'csv'}
DB_FILE = 'database.db'

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = "supersecretkey"  # Needed for flashing messages

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def standardize_dataframe(df):
    # Example: Map real estate multifamily columns to a standard set
    column_map = {
        'Property Name': 'property_name',
        'Address': 'address',
        'Units': 'num_units',
        'Year Built': 'year_built',
        # Add more mappings as needed for your datasets
    }
    df = df.rename(columns=lambda col: column_map.get(col, col.lower().replace(" ", "_")))
    # Fill missing columns with None
    for col in column_map.values():
        if col not in df.columns:
            df[col] = None
    # Reorder columns
    df = df[list(column_map.values())]
    return df

def save_to_db(df):
    try:
        conn = sqlite3.connect(DB_FILE)
        df.to_sql('properties', conn, if_exists='append', index=False)
        conn.close()
    except Exception as e:
        raise Exception(f"Database error: {str(e)}")

@app.route('/', methods=['GET', 'POST'])
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        flash("No file part in the request.", "error")
        return redirect(url_for('index'))
    file = request.files['file']
    if file.filename == '':
        flash("No file selected.", "error")
        return redirect(url_for('index'))
    if not allowed_file(file.filename):
        flash("Unsupported file type. Please upload .xls, .xlsx, or .csv files.", "error")
        return redirect(url_for('index'))
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    try:
        file.save(filepath)
        # Read the file
        if filename.endswith('.csv'):
            df = pd.read_csv(filepath)
        else:
            df = pd.read_excel(filepath)
    except Exception as e:
        flash(f"Error reading the file: {str(e)}", "error")
        return redirect(url_for('index'))
    try:
        df_standard = standardize_dataframe(df)
    except Exception as e:
        flash(f"Error standardizing the data: {str(e)}", "error")
        return redirect(url_for('index'))
    try:
        save_to_db(df_standard)
    except Exception as e:
        flash(f"Error saving to the database: {str(e)}", "error")
        return redirect(url_for('index'))
    try:
        output_filename = f"standardized_{filename}.csv"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
        df_standard.to_csv(output_path, index=False)
    except Exception as e:
        flash(f"Error saving the output file: {str(e)}", "error")
        return redirect(url_for('index'))
    flash("File uploaded and processed successfully!", "success")
    return render_template('index.html', download_link=url_for('download_file', filename=output_filename))

@app.route('/uploads/<filename>')
def download_file(filename):
    try:
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)
    except Exception as e:
        flash(f"Error downloading the file: {str(e)}", "error")
        return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
