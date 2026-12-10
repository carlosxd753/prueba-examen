# Informe técnico: automatización de red Cisco
**Unidad didáctica:** ____  **Bloque:** ____
**Estudiantes:** ____  **Fecha de entrega:** ____
**Repositorio Git:** ____

## 1. Introducción
Problema: administrar de forma manual varios equipos es lento y propenso a errores.
Objetivo: automatizar inventario, configuración y notificación.

## 2. Desarrollo
Flujo: Jenkins → contenedor → APIs (DNA Center, Meraki, RESTCONF) / Ansible → CSV y Webex.

| Decisión | Justificación | Aporte a la solución |
|---|---|---|
| Python y requests | Sintaxis clara y control directo de las API REST | Un solo lenguaje para consultar, configurar y reportar |
| RESTCONF | Usa HTTPS, JSON y modelos YANG | Cambios estructurados y verificables con GET |
| Ansible | Declarativo y sin agentes | Configuración repetible y respaldos |
| Docker | Mismas dependencias en cualquier host | Ejecución reproducible |
| Jenkins | Pipeline como código | Pruebas antes del despliegue |
| Variables de entorno y credenciales de Jenkins | Los secretos no entran al repositorio | Menor riesgo de filtración |
| Simulación por defecto | Evita cambios accidentales | Despliegue controlado con --apply |

(Incluir aquí los scripts, Dockerfile, Jenkinsfile y playbook.)

## 3. Evidencias (capturas propias)
- [ ] Historial de Git (`git log --oneline --graph`)
- [ ] Pipeline de Jenkins en verde
- [ ] Reporte CSV generado
- [ ] Mensaje recibido en Webex
- [ ] `show ip interface brief` antes y después
- [ ] Ejecución del playbook

## 4. Conclusiones
Redactar según los resultados obtenidos en el laboratorio.
