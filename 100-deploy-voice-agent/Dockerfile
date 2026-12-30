# The recipe a web host follows to run the voice agent. Any host that takes a Dockerfile can use it.
# There is no key here, and there must never be one: the host passes the key in as a setting when it starts the server.
FROM python:3.14-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Files are named one by one, so a private file such as .env can never slip in.
COPY voice_server.py talk.html agent.json ./
# The program doesn't need administrator rights, so it doesn't get them.
RUN useradd --no-create-home agent
USER agent
CMD ["python", "voice_server.py", "serve", "--public"]
