# 1. Bruk en offisiell, lettvektig Python-versjon som base
FROM python:3.12-slim

# 2. Sett arbeidsmappen inne i containeren
WORKDIR /app

# 3. Kopier requirements-filen og installer pakkene
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Kopier resten av koden din (app.py og templates) inn i containeren
COPY . .

# 5. Fortell Docker at port 5000 skal være tilgjengelig på utsiden
EXPOSE 5000

# 6. Sett miljøvariabler for Flask
ENV FLASK_APP=app.py
ENV FLASK_ENV=production

# 7. Kjør serveren. Vi bruker host=0.0.0.0 for at den skal være tilgjengelig utenfor containeren
CMD ["flask", "run", "--host=0.0.0.0", "--port=5000"]