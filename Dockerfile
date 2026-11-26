FROM python:3.12-slim
RUN useradd -r -u 10001 caf
WORKDIR /app
COPY caf_crosswalk ./caf_crosswalk
COPY data ./data
USER 10001
EXPOSE 8080
HEALTHCHECK CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/health').status==200 else 1)"
CMD ["python", "-m", "caf_crosswalk", "serve", "--host", "0.0.0.0", "--port", "8080"]
