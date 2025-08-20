# Real Estate Spreadsheet Formatter

A web app to upload real estate/multifamily Excel or CSV files and convert them to a standardized format.

## Features

- Upload `.xls`, `.xlsx`, or `.csv` files
- Automatically standardizes columns and order
- Download the standardized file
- Data is saved to an SQLite database
- Error handling and user feedback

## Usage

1. Install requirements:

   ```
   pip install -r requirements.txt
   ```

2. Run the app:

   ```
   python app.py
   ```

3. Open [http://localhost:5000](http://localhost:5000) in your browser.

## Deployment

- Add a `Procfile` for Heroku/Render if needed.
- For Docker, create a `Dockerfile` (see below for a sample).

## Extend

- Edit `standardize_dataframe` in `app.py` to add more mappings or rules.
- Change database logic in `save_to_db` if you wish to use PostgreSQL/MySQL.

## Sample Dockerfile

```
FROM python:3.11
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "app.py"]
```
