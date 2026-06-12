FROM python:3.11-slim

RUN apt-get update && apt-get install -y fonts-noto-cjk && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .

CMD ["gunicorn", "手机工具:app", "--bind", "0.0.0.0:10000", "--timeout", "120"]
