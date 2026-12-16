FROM python:3.12-alpine
RUN pip install --no-cache-dir pytest==8.4.2
COPY ejecutar.py /opt/ejecutar.py
USER 65534:65534
ENV PYTHONDONTWRITEBYTECODE=1
ENTRYPOINT ["python", "-I", "/opt/ejecutar.py"]
