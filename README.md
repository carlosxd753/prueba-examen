# netauto

1. `cp .env.example .env` y complete los datos (sin comillas).
2. `docker build -t netauto .`
3. Reporte: `docker run --env-file .env netauto report`
4. Simular cambio: `docker run --env-file .env netauto configure`
5. Aplicar: agregue `--apply`
6. Ansible: `docker run --env-file .env --entrypoint ansible-playbook netauto -i ansible/inventory.yml ansible/playbook.yml`

Jenkins: requiere Docker y una credencial tipo "Secret file" con id `netauto-env`.
En el router: `ip http secure-server`, `restconf` y SSH habilitado.
