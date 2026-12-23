FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY parkpermit/ ./parkpermit/
COPY run.py seed.py ./

EXPOSE 5000

CMD ["python", "-m", "flask", "--app", "parkpermit:create_app(weak=None)", "run", "--host=0.0.0.0", "--port=5000"]