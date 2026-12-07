"""Ponto de entrada: gunicorn app:app"""
from clinica import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
