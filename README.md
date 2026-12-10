netauto

Proyecto del curso para automatizar tareas en un router Cisco CSR1000v. Crea una interfaz Loopback por RESTCONF, pone el banner y respalda la configuración con Ansible, genera un reporte de interfaces en CSV y avisa por Webex.

Qué usamos
DEVASC VM y router CSR1000v en VirtualBox
Python, RESTCONF y Ansible
Docker y Jenkins
API de Webex
Antes de empezar

En el router deben estar activos SSH y RESTCONF:

ip http secure-server
ip http authentication local
restconf

Copiar .env.example como .env y llenar los datos del router y de Webex, sin comillas. En el laboratorio usamos VERIFY_TLS=false porque el certificado del router es autofirmado. El archivo .env no se sube al repositorio.

Cómo ejecutarlo

Construir la imagen:

docker build -t netauto .

Ver el cambio sin aplicarlo, y luego aplicarlo:

docker run --env-file .env netauto configure
docker run --env-file .env netauto configure --apply

Generar el reporte (queda en reports/):

docker run --env-file .env -v "$PWD/reports:/srv/reports" netauto report

Ejecutar el playbook (el respaldo queda en ansible/backup/):

docker run --env-file .env -e ANSIBLE_HOST_KEY_CHECKING=False \
  -v "$PWD/ansible/backup:/srv/ansible/backup" \
  --entrypoint ansible-playbook netauto \
  -i ansible/inventory.yml ansible/playbook.yml

Si las carpetas dan error de permisos: chmod 777 reports ansible/backup.

Pruebas:

docker run --rm --entrypoint sh netauto -c "flake8 --max-line-length 90 app tests && python -m pytest -q"
Jenkins

El pipeline construye la imagen, corre las pruebas y genera el reporte. Si se marca APPLY, también aplica los cambios en el router.

Necesita acceso a Docker y una credencial de tipo Secret file con el id netauto-env, que es el archivo .env.

Problemas que tuvimos
El Docker de la VM es antiguo: usamos la imagen python:3.12-slim-bullseye y arrancamos Jenkins con --security-opt seccomp=unconfined.
El router solo acepta algoritmos SSH antiguos, así que los habilitamos en el inventario de Ansible. Esto es solo para laboratorio.
