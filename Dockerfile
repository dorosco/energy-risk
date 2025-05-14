FROM python:3.11-slim-bookworm

LABEL Name="Energy Risk Pricing" Version=1..0.0
LABEL org.opencontainers.image.source = "https://gitlab.com/dorosco/energy-risk"

ARG srcDir=src
WORKDIR /app
COPY $srcDir/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . ./app

EXPOSE 5000

CMD ["taipy", "run", "main.py"]
