FROM python:3.13.14-slim-trixie
COPY testserver.py /opt/testserver.py
USER 10001:10001
EXPOSE 8000
CMD ["python", "/opt/testserver.py", "0.0.0.0", "8000"]
