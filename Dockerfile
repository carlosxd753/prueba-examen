FROM python:3.12-slim-bullseye
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && ansible-galaxy collection install cisco.ios -p /usr/share/ansible/collections
COPY . .
RUN useradd -m netauto && chown -R netauto /srv
USER netauto
ENTRYPOINT ["python", "-m", "app.main"]
CMD ["report"]
