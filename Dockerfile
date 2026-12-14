FROM python:3.12-slim
WORKDIR /app
COPY server/ /app/server/
COPY skills/ /app/skills/
ENV NOVEL_WRITER_ROOT=/data PORT=8000 PYTHONUNBUFFERED=1
VOLUME /data
EXPOSE 8000
# NOVEL_WRITER_TOKEN (>=16 chars) must be supplied at run time.
CMD ["python", "server/novel_writer_mcp.py", "--http", "--host", "0.0.0.0"]
