---
title: "Infraestructura cloud basada en Proxmox (FP Challenge Labs · IES La Sénia)"
author: "Hector V."
date: "19.11.2026"
subject: "Proyecto Intermodular (PIM) · 2º ASIR"
titlepage: true
titlepage-rule-height: 0
titlepage-background: 0-Template/portada.jpg
toc-own-page: true
toc: true
titlepage-text-color: ffffff
header-includes:
  - |
    \usepackage{pgfgantt}
    \usepackage{pdflscape}
    \usetikzlibrary{arrows.meta,positioning}
    \usepackage{etoolbox}
    \AtBeginEnvironment{longtable}{\footnotesize}
    \definecolor{cPIM}{HTML}{7B5EA7}
    \definecolor{cSRI}{HTML}{2F6DB5}
    \definecolor{cSAD}{HTML}{C0392B}
    \definecolor{cASGBD}{HTML}{2E8B57}
    \definecolor{cIAW}{HTML}{D4A017}
    \definecolor{cEIE}{HTML}{E67E22}
    \definecolor{cING}{HTML}{7F8C8D}
    \def\pgfcalendarmonthshortname#1{\ifcase#1\or Ene\or Feb\or Mar\or Abr\or May\or Jun\or Jul\or Ago\or Sep\or Oct\or Nov\or Dic\fi}
    \newsavebox{\ganttbox}
    \newcommand{\fitwidth}[1]{\savebox{\ganttbox}{#1}\ifdim\wd\ganttbox>\linewidth\resizebox{\linewidth}{!}{\usebox{\ganttbox}}\else\usebox{\ganttbox}\fi}
    \newcommand{\etq}[2]{\colorbox{#1}{\textcolor{white}{\strut\footnotesize\,#2\,}}}
    \newcommand{\etqs}[2]{\colorbox{#1}{\textcolor{white}{\tiny\strut\,#2\,}}}
    \newcommand{\kcard}[4]{\par\noindent\fcolorbox{black!35}{white}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{\raggedright\scriptsize\textbf{#1}\ #2\par\vspace{0.7mm}#3#4}}\par\vspace{1.8mm}}
---

# Plan de acción: Proyecto Cloud Educativo (Proxmox) · 2º ASIR


## 1. Resumen y alcance

El proyecto consiste en **diseñar, instalar y configurar una "U" con Proxmox VE** para alojarla en un Centro de Proceso de Datos (modelo *housing*), y construir sobre ella los servicios que exige el PIM. Se trabaja en dos fases técnicas (según el enunciado del PIM) más una fase previa de planificación y una final de cierre.

**Referencia técnica tomada del Proyecto Cloud Educativo:**

| Elemento | Especificación |
|--------------------|--------------------------------------------------------------------------------|
| CPU | 2 × Intel Xeon Silver 4410Y (24 cores / 48 threads) |
| RAM | 256 GB DDR5 ECC |
| Almacenamiento | NVMe U.2 en **RAID 1** (SO y datos) + SSD SATA (copias) |
| Red | 2 × 10 GbE + 2 × 1 GbE |
| Capacidad objetivo | 50-60 VMs definidas · 15-20 VMs simultáneas |
| Almacenamiento Proxmox | LVM-Thin (ZFS / Ceph como ampliación futura) |
| Redes | `vmbr0` gestión (VLAN 10) · `vmbr1` laboratorios (VLAN 20, 21) · `vmbr2` servicios/externo (VLAN 30, 31) |
| Automatización | Cloud-Init, Terraform, Ansible (introductorio) |
| Observabilidad | Prometheus, Grafana, LibreNMS, Grafana k6 |

**Requisitos del PIM a cubrir:**

- R1 · Acceso con VPN
- R2 · Administración remota
- R3 · Monitorización
- R4 · DHCP, DNS, Apache
- R5 · Securización de todas las fases
- R6 · VPCs *on premise*
- R7 · Gestión de usuarios
- R8 · VM con MongoDB como servidor de respaldo de MongoDB del IES
- R9 · Sistema de gestión básico (CRUD) sobre varias tablas
- R10 · Documentación entregada en Aules

---

## 2. Etiquetas de asignatura (2º ASIR)

Cada tarjeta lleva **una etiqueta principal** (la asignatura que más pesa) y, si procede, etiquetas secundarias.

| Etiqueta | Asignatura | Qué aporta al proyecto |
|----------|--------------------------------|----------------------------------------------------------|
| `SRI` | Servicios de Red e Internet | DHCP, DNS, VPN, VLAN, Apache, administración remota |
| `SAD` | Seguridad y Alta Disponibilidad | Hardening, firewall, RAID, backups, cifrado, pruebas de seguridad |
| `ASGBD` | Administración de Sistemas Gestores de Bases de Datos | MongoDB de respaldo, modelo de datos del CRUD |
| `IAW` | Implantación de Aplicaciones Web | Apache, aplicación CRUD, despliegue web |
| `PIM` | Proyecto Intermodular | Diseño, Proxmox, documentación, metodología, integración |
| `EIE` | Empresa e Iniciativa Emprendedora | Costes, modelo de servicio housing, valoración económica |
| `ING` | Inglés Técnico | Documentación técnica y resumen en inglés |

```{=latex}
\begin{center}
\etq{cPIM}{PIM}\ \etq{cSRI}{SRI}\ \etq{cSAD}{SAD}\ \etq{cASGBD}{ASGBD}\ \etq{cIAW}{IAW}\ \etq{cEIE}{EIE}\ \etq{cING}{ING}\\[1mm]
{\scriptsize Las barras de los diagramas de Gantt usan el color de la etiqueta principal de cada tarea.}
\end{center}
```

> **Nota:** el listado se ha basado en el currículo habitual de 2º ASIR. Si en vuestro centro cambia algún módulo, basta con renombrar la etiqueta; el resto del plan no cambia.

---

## 3. Calendario general

> **Supuesto:** el proyecto arranca el 23/11/2026 y se entrega antes de la FCT (finales de marzo de 2027). Ajustad las fechas al calendario oficial del IES y a la fecha límite de Aules.

| Sprint | Fechas | Foco |
|----------|----------------------|--------------------------------------------------------------------|
| S1 | 23/11 - 04/12 | Fase 0 · Análisis y planificación |
| S2 | 07/12 - 22/12 | Fase 1 · Estudio HW y Proxmox virtualizado |
| Pausa | 23/12 - 07/01 | Vacaciones de Navidad |
| S3 | 08/01 - 22/01 | Cierre Fase 1 + inicio Fase 2 |
| S4 | 25/01 - 05/02 | Fase 2 · Instalación y puesta en marcha |
| S5 | 08/02 - 19/02 | Fase 3 · Servicios de red y acceso |
| S6 | 22/02 - 05/03 | Fase 3 · Datos, aplicación y monitorización |
| S7 | 08/03 - 26/03 | Fases 4 y 5 · Seguridad, pruebas y entrega |

```{=latex}
\begin{center}
{\small\textbf{Visión global del proyecto}}\\[2mm]
\fitwidth{%
\begin{ganttchart}[time slot format=isodate, x unit=0.115cm, y unit chart=0.58cm, y unit title=0.5cm, title height=1, bar height=0.62, title label font=\tiny, bar label font=\scriptsize, milestone label font=\scriptsize, milestone height=0.62, hgrid, vgrid={draw=gray!25}, calendar week text={\startday/\startmonth}, milestone/.append style={fill=black, draw=black}]{2026-11-23}{2027-03-25}
\gantttitlecalendar{year, month=shortname, week=1} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{F0 Análisis y planificación}{2026-11-23}{2026-12-04} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{F1 Estudio HW y Proxmox virtualizado}{2026-12-07}{2027-01-13} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{F2 Diseño e instalación de la U}{2027-01-18}{2027-02-12} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{F3 Servicios y requisitos del PIM}{2027-02-08}{2027-03-05} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{F4 Securización y pruebas}{2027-03-01}{2027-03-12} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{F5 Documentación y entrega}{2027-03-08}{2027-03-25} \\
\ganttmilestone{M0 Backlog y tablero listos}{2026-12-04} \\
\ganttmilestone{M1 Proxmox virtualizado operativo}{2027-01-15} \\
\ganttmilestone{M2 U instalada en el CPD}{2027-02-10} \\
\ganttmilestone{M3 Servicios funcionando}{2027-03-05} \\
\ganttmilestone{M4 Entrega en Aules}{2027-03-19}
\end{ganttchart}}
\end{center}
```

---

## 4. Programa de acción por fases

### Fase 0 · Análisis y planificación (Sprint 1)

**Objetivo:** dejar listo el entorno de trabajo, el backlog y el tablero Kanban.

| ID | Tarea | Etiquetas | Req. | Entregable | Criterio de "Hecho" |
|------|---------------------------|-----------|-----|-----------------------|----------------------------|
| T-001 | Repositorio y flujo de documentación (Markdown + Vim + Pandoc) | `PIM` | R10 | Repo con plantilla de documento y script de exportación | Se genera un PDF desde Markdown con un comando |
| T-002 | Análisis de requisitos y alcance | `PIM` | R1-R10 | Documento de requisitos y matriz de trazabilidad | Revisado y validado por el tutor |
| T-003 | Backlog inicial, tablero Kanban y planificación de sprints | `PIM` | R10 | Tablero con todas las tarjetas creadas | Todas las tareas con etiqueta, responsable y estimación |
| T-004 | Plan de riesgos y calendario (Pomodoro / gestión de tiempo) | `PIM` | - | Registro de riesgos | Riesgos con probabilidad, impacto y mitigación |
| T-005 | Estimación de costes del housing y modelo de servicio | `EIE` | - | Hoja de costes (HW, energía, housing, mantenimiento) | Presupuesto con totales y supuestos documentados |

```{=latex}
\begin{center}
{\small\textbf{Fase 0 · Análisis y planificación}}\\[2mm]
\fitwidth{%
\begin{ganttchart}[time slot format=isodate, x unit=0.550cm, y unit chart=0.58cm, y unit title=0.5cm, title height=1, bar height=0.62, title label font=\tiny, bar label font=\scriptsize, milestone label font=\scriptsize, milestone height=0.62, hgrid, vgrid={draw=gray!25}, calendar week text={\startday/\startmonth}, milestone/.append style={fill=black, draw=black}]{2026-11-23}{2026-12-04}
\gantttitlecalendar{year, month=shortname, day} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-001 · PIM · Repo y flujo Markdown}{2026-11-23}{2026-11-25} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-002 · PIM · Análisis de requisitos}{2026-11-23}{2026-11-27} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-003 · PIM · Backlog y tablero Kanban}{2026-11-30}{2026-12-03} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-004 · PIM · Plan de riesgos}{2026-11-30}{2026-12-02} \\
\ganttbar[bar/.append style={fill=cEIE, draw=cEIE}]{T-005 · EIE · Costes y modelo housing}{2026-12-02}{2026-12-04} \\
\ganttmilestone{M0 Backlog listo}{2026-12-04}
\end{ganttchart}}
\end{center}
```

---

### Fase 1 · Estudio del HW y Proxmox virtualizado (Sprints 2-3)

**Objetivo (según PIM):** estudiar las especificaciones HW del housing y **virtualizar el servidor Proxmox en nuestras propias máquinas**, documentando cada paso.

| ID | Tarea | Etiquetas | Req. | Entregable | Criterio de "Hecho" |
|------|---------------------------|-----------|-----|-----------------------|----------------------------|
| T-101 | Inventario y estudio de especificaciones HW del housing | `PIM` | R10 | Ficha técnica del servidor | Todos los componentes documentados |
| T-102 | Dimensionado: 50-60 VMs definidas, 15-20 simultáneas | `PIM` | - | Tabla de reparto CPU/RAM/disco | Cálculo justificado y revisado |
| T-103 | Plan de direccionamiento IP y VLAN (10, 20, 21, 30, 31) | `SRI` | R6 | Tabla de subredes y diagrama lógico | Sin solapamientos y con rangos reservados |
| T-104 | Instalar Proxmox VE en máquina propia (virtualización anidada) | `PIM` | - | Proxmox accesible por web | Se accede a la consola web y se crea una VM de prueba |
| T-105 | Bridges `vmbr0/1/2` y VLAN-aware | `SRI` | R6 | Configuración de red exportada | VMs en distintas VLAN con aislamiento verificado |
| T-106 | Almacenamiento LVM-Thin y simulación de RAID 1 | `SAD` · `PIM` | R5 | Pools creados y prueba de fallo de disco | Se simula la caída de un disco y los datos siguen disponibles |
| T-107 | Plantillas de VM y Cloud-Init | `PIM` | - | Al menos 2 plantillas (Linux y servicio) | Se clona una VM con IP, usuario y clave SSH automáticos |
| T-108 | Documentación de la Fase 1 | `PIM` · `ING` | R10 | Documento de Fase 1 y glosario en inglés | Reproducible paso a paso por otro compañero |

```{=latex}
\begin{center}
{\small\textbf{Fase 1 · Estudio HW y Proxmox virtualizado}}\\[2mm]
\fitwidth{%
\begin{ganttchart}[time slot format=isodate, x unit=0.237cm, y unit chart=0.58cm, y unit title=0.5cm, title height=1, bar height=0.62, title label font=\tiny, bar label font=\scriptsize, milestone label font=\scriptsize, milestone height=0.62, hgrid, vgrid={draw=gray!25}, calendar week text={\startday/\startmonth}, milestone/.append style={fill=black, draw=black}]{2026-12-07}{2027-01-15}
\gantttitlecalendar{year, month=shortname, week=1} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-101 · PIM · Inventario HW}{2026-12-07}{2026-12-10} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-102 · PIM · Dimensionado}{2026-12-11}{2026-12-15} \\
\ganttbar[bar/.append style={fill=cSRI, draw=cSRI}]{T-103 · SRI · Plan IP y VLAN}{2026-12-11}{2026-12-16} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-104 · PIM · Instalar Proxmox anidado}{2026-12-14}{2026-12-18} \\
\ganttbar[bar/.append style={fill=cSRI, draw=cSRI}]{T-105 · SRI · Bridges y VLAN}{2026-12-17}{2026-12-22} \\
\ganttbar[bar/.append style={fill=gray!45, draw=gray!60}]{Pausa navideña}{2026-12-23}{2027-01-07} \\
\ganttbar[bar/.append style={fill=cSAD, draw=cSAD}]{T-106 · SAD · LVM-Thin y RAID 1}{2027-01-08}{2027-01-13} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-107 · PIM · Plantillas y Cloud-Init}{2027-01-11}{2027-01-15} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-108 · PIM · Documentar Fase 1}{2027-01-14}{2027-01-15} \\
\ganttmilestone{M1 Proxmox virtualizado operativo}{2027-01-15}
\end{ganttchart}}
\end{center}
```

---

### Fase 2 · Diseño, instalación y configuración de la U (Sprints 3-4)

**Objetivo (según PIM):** diseñar, instalar y configurar la U con Proxmox para instalarla en el CPD en modelo *housing*.

| ID | Tarea | Etiquetas | Req. | Entregable | Criterio de "Hecho" |
|------|---------------------------|-----------|-----|-----------------------|----------------------------|
| T-201 | Diseño final de la arquitectura (físico + lógico) | `PIM` · `SRI` | R6 | Diagramas de arquitectura | Aprobado por el tutor |
| T-202 | Checklist de adecuación HW y BIOS (RAM, NVMe, NICs, VT-x/VT-d) | `PIM` | - | Checklist firmado | Todos los componentes reconocidos |
| T-203 | Instalación de Proxmox VE en el servidor definitivo | `PIM` | - | Nodo operativo | Acceso web, red y storage correctos |
| T-204 | Hardening base de Proxmox (2FA, usuarios, firewall, repos, NTP) | `SAD` | R5 | Informe de hardening | Pasa la lista de comprobación de seguridad |
| T-205 | Copias de seguridad y snapshots (vzdump; PBS a nivel conceptual) | `SAD` | R5 | Política de backup y prueba de restauración | Se restaura una VM completa desde copia |
| T-206 | Instalación física en rack del CPD (cableado y alimentación) | `PIM` | - | Acta de instalación con fotos y etiquetado | Servidor accesible desde la red del centro |
| T-207 | Validación post-instalación | `PIM` · `SRI` | - | Informe de pruebas | Red, storage y consola web verificados desde fuera del CPD |

```{=latex}
\begin{center}
{\small\textbf{Fase 2 · Diseño e instalación de la U}}\\[2mm]
\fitwidth{%
\begin{ganttchart}[time slot format=isodate, x unit=0.420cm, y unit chart=0.58cm, y unit title=0.5cm, title height=1, bar height=0.62, title label font=\tiny, bar label font=\scriptsize, milestone label font=\scriptsize, milestone height=0.62, hgrid, vgrid={draw=gray!25}, calendar week text={\startday/\startmonth}, milestone/.append style={fill=black, draw=black}]{2027-01-18}{2027-02-10}
\gantttitlecalendar{year, month=shortname, day} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-201 · PIM · Arquitectura final}{2027-01-18}{2027-01-21} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-202 · PIM · Checklist HW y BIOS}{2027-01-18}{2027-01-20} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-203 · PIM · Instalar Proxmox}{2027-01-22}{2027-01-27} \\
\ganttbar[bar/.append style={fill=cSAD, draw=cSAD}]{T-204 · SAD · Hardening base}{2027-01-26}{2027-02-01} \\
\ganttbar[bar/.append style={fill=cSAD, draw=cSAD}]{T-205 · SAD · Backups y snapshots}{2027-02-01}{2027-02-04} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-206 · PIM · Instalación en rack}{2027-02-01}{2027-02-03} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-207 · PIM · Validación}{2027-02-05}{2027-02-10} \\
\ganttmilestone{M2 U instalada en el CPD}{2027-02-10}
\end{ganttchart}}
\end{center}
```

---

### Fase 3 · Servicios y requisitos del PIM (Sprints 5-6)

**Objetivo:** desplegar sobre la plataforma todos los servicios obligatorios.

| ID | Tarea | Etiquetas | Req. | Entregable | Criterio de "Hecho" |
|------|---------------------------|-----------|-----|-----------------------|----------------------------|
| T-301 | Servidor VPN (WireGuard u OpenVPN) | `SRI` · `SAD` | R1 | VPN con clientes de prueba | Acceso a gestión solo por VPN |
| T-302 | Administración remota (SSH con claves, host bastión) | `SRI` · `SAD` | R2 | Guía de acceso remoto | Sin login por contraseña ni acceso root directo |
| T-303 | Servidor DHCP (reservas por VLAN) | `SRI` | R4 | VM/LXC DHCP | Clientes de cada VLAN reciben IP correcta |
| T-304 | Servidor DNS (zona interna directa e inversa) | `SRI` | R4 | VM/LXC DNS | Resolución interna y reenvío externo correctos |
| T-305 | Servidor Apache (virtual hosts y HTTPS) | `IAW` · `SRI` | R4 | Apache con certificado | Sitio accesible por nombre DNS y HTTPS |
| T-306 | VPCs *on premise* (redes aisladas por laboratorio) | `SRI` · `SAD` | R6 | 2 VPCs con reglas de firewall | Una VPC no alcanza a la otra salvo regla explícita |
| T-307 | Gestión de usuarios y roles (RBAC en Proxmox, realms) | `SAD` · `PIM` | R7 | Roles: admin, profesor, alumno | Cada rol solo ve y gestiona sus recursos |
| T-308 | VM MongoDB como respaldo del MongoDB del IES (réplica o copia programada) | `ASGBD` · `SAD` | R8 | VM MongoDB y procedimiento de sincronización | Los datos se replican y se restaura una copia con éxito |
| T-309 | Aplicación de gestión (CRUD) con varias tablas | `IAW` · `ASGBD` | R9 | App desplegada con modelo de datos | Altas, bajas, modificaciones y consultas funcionan sobre >=3 tablas |
| T-310 | Monitorización (Prometheus + Grafana, LibreNMS opcional) | `SRI` · `PIM` | R3 | Dashboards y alertas | Alerta de prueba recibida |
| T-311 | Automatización con Cloud-Init, Terraform y Ansible | `PIM` | - | Despliegue de una VM completa desde código | Mismo resultado al repetir el despliegue |

```{=latex}
\begin{center}
{\small\textbf{Fase 3 · Servicios y requisitos del PIM}}\\[2mm]
\fitwidth{%
\begin{ganttchart}[time slot format=isodate, x unit=0.420cm, y unit chart=0.58cm, y unit title=0.5cm, title height=1, bar height=0.62, title label font=\tiny, bar label font=\scriptsize, milestone label font=\scriptsize, milestone height=0.62, hgrid, vgrid={draw=gray!25}, calendar week text={\startday/\startmonth}, milestone/.append style={fill=black, draw=black}]{2027-02-08}{2027-03-05}
\gantttitlecalendar{year, month=shortname, day} \\
\ganttbar[bar/.append style={fill=cSRI, draw=cSRI}]{T-301 · SRI · VPN}{2027-02-08}{2027-02-12} \\
\ganttbar[bar/.append style={fill=cSRI, draw=cSRI}]{T-302 · SRI · Administración remota}{2027-02-08}{2027-02-10} \\
\ganttbar[bar/.append style={fill=cSRI, draw=cSRI}]{T-303 · SRI · DHCP}{2027-02-11}{2027-02-15} \\
\ganttbar[bar/.append style={fill=cSRI, draw=cSRI}]{T-304 · SRI · DNS}{2027-02-11}{2027-02-17} \\
\ganttbar[bar/.append style={fill=cIAW, draw=cIAW}]{T-305 · IAW · Apache y HTTPS}{2027-02-17}{2027-02-22} \\
\ganttbar[bar/.append style={fill=cSRI, draw=cSRI}]{T-306 · SRI · VPCs on premise}{2027-02-15}{2027-02-24} \\
\ganttbar[bar/.append style={fill=cSAD, draw=cSAD}]{T-307 · SAD · Usuarios y roles}{2027-02-17}{2027-02-23} \\
\ganttbar[bar/.append style={fill=cASGBD, draw=cASGBD}]{T-308 · ASGBD · MongoDB de respaldo}{2027-02-22}{2027-03-01} \\
\ganttbar[bar/.append style={fill=cIAW, draw=cIAW}]{T-309 · IAW · Aplicación CRUD}{2027-02-15}{2027-03-02} \\
\ganttbar[bar/.append style={fill=cSRI, draw=cSRI}]{T-310 · SRI · Monitorización}{2027-02-22}{2027-03-02} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-311 · PIM · Automatización IaC}{2027-03-01}{2027-03-05} \\
\ganttmilestone{M3 Servicios funcionando}{2027-03-05}
\end{ganttchart}}
\end{center}
```

---

### Fase 4 · Securización transversal y pruebas (Sprint 7)

**Objetivo:** cumplir R5 (*securización de todas las fases*) y validar el conjunto.

| ID | Tarea | Etiquetas | Req. | Entregable | Criterio de "Hecho" |
|------|---------------------------|-----------|-----|-----------------------|----------------------------|
| T-401 | Hardening de servicios (Apache, MongoDB, DNS, VPN) | `SAD` | R5 | Informe con configuración segura | Sin servicios ni puertos innecesarios abiertos |
| T-402 | Pruebas de recuperación (restore de backup, caída de disco, reinicio del nodo) | `SAD` | R5 | Informe de pruebas | Servicios recuperados en el tiempo objetivo |
| T-403 | Pruebas de carga (Grafana k6) sobre la aplicación | `IAW` · `PIM` | R9 | Informe de rendimiento | Resultados con métricas y conclusiones |
| T-404 | Auditoría de seguridad con checklist | `SAD` | R5 | Checklist y plan de corrección | Hallazgos críticos resueltos |

```{=latex}
\begin{center}
{\small\textbf{Fase 4 · Securización y pruebas}}\\[2mm]
\fitwidth{%
\begin{ganttchart}[time slot format=isodate, x unit=0.550cm, y unit chart=0.58cm, y unit title=0.5cm, title height=1, bar height=0.62, title label font=\tiny, bar label font=\scriptsize, milestone label font=\scriptsize, milestone height=0.62, hgrid, vgrid={draw=gray!25}, calendar week text={\startday/\startmonth}, milestone/.append style={fill=black, draw=black}]{2027-03-01}{2027-03-12}
\gantttitlecalendar{year, month=shortname, day} \\
\ganttbar[bar/.append style={fill=cSAD, draw=cSAD}]{T-401 · SAD · Hardening de servicios}{2027-03-01}{2027-03-05} \\
\ganttbar[bar/.append style={fill=cSAD, draw=cSAD}]{T-402 · SAD · Pruebas de recuperación}{2027-03-08}{2027-03-11} \\
\ganttbar[bar/.append style={fill=cSAD, draw=cSAD}]{T-404 · SAD · Auditoría con checklist}{2027-03-10}{2027-03-12} \\
\ganttbar[bar/.append style={fill=cIAW, draw=cIAW}]{T-403 · IAW · Pruebas de carga k6}{2027-03-08}{2027-03-10}
\end{ganttchart}}
\end{center}
```

---

### Fase 5 · Documentación, entrega y cierre (Sprint 7)

| ID | Tarea | Etiquetas | Req. | Entregable | Criterio de "Hecho" |
|------|---------------------------|-----------|-----|-----------------------|----------------------------|
| T-501 | Documentación final (Markdown -> PDF con Pandoc) | `PIM` | R10 | Memoria completa | Revisada, sin enlaces rotos y con índice |
| T-502 | Resumen técnico y manual de uso en inglés | `ING` | R10 | Documento breve en inglés | Revisado por el profesor de inglés |
| T-503 | Valoración económica y modelo de servicio | `EIE` | - | Anexo económico | Coherente con T-005 |
| T-504 | Presentación y demo | `PIM` | - | Diapositivas y guion de demo | Ensayo cronometrado |
| T-505 | Subida a Aules y retrospectiva final | `PIM` | R10 | Entrega confirmada | Confirmación de recepción en Aules |

```{=latex}
\begin{center}
{\small\textbf{Fase 5 · Documentación y entrega}}\\[2mm]
\fitwidth{%
\begin{ganttchart}[time slot format=isodate, x unit=0.550cm, y unit chart=0.58cm, y unit title=0.5cm, title height=1, bar height=0.62, title label font=\tiny, bar label font=\scriptsize, milestone label font=\scriptsize, milestone height=0.62, hgrid, vgrid={draw=gray!25}, calendar week text={\startday/\startmonth}, milestone/.append style={fill=black, draw=black}]{2027-03-08}{2027-03-19}
\gantttitlecalendar{year, month=shortname, day} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-501 · PIM · Memoria final}{2027-03-08}{2027-03-19} \\
\ganttbar[bar/.append style={fill=cING, draw=cING}]{T-502 · ING · Resumen en inglés}{2027-03-15}{2027-03-18} \\
\ganttbar[bar/.append style={fill=cEIE, draw=cEIE}]{T-503 · EIE · Anexo económico}{2027-03-15}{2027-03-17} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-504 · PIM · Presentación y demo}{2027-03-16}{2027-03-19} \\
\ganttbar[bar/.append style={fill=cPIM, draw=cPIM}]{T-505 · PIM · Entrega en Aules}{2027-03-19}{2027-03-19} \\
\ganttmilestone{M4 Entrega en Aules}{2027-03-19}
\end{ganttchart}}
\end{center}
```

---

## 5. Tablero Kanban

### 5.1 Columnas y límites WIP

| # | Columna | Significado | Límite WIP |
|----|--------------------|--------------------------------------------------|--------------------------|
| 1 | **Backlog** | Tareas identificadas, aún sin refinar | Sin límite |
| 2 | **Preparada** | Refinada y lista para empezar (*Definition of Ready*) | 8 |
| 3 | **En curso** | Alguien está trabajando en ella | 2 por persona / 6 en el equipo |
| 4 | **En revisión** | Trabajo terminado, pendiente de revisión por un compañero | 4 |
| 5 | **En validación** | Se prueba en el entorno real contra los criterios de aceptación | 3 |
| 6 | **Hecha** | Cumple la *Definition of Done* y está documentada | Sin límite |
| 7 | **Bloqueada** (carril lateral) | Depende de algo externo (CPD, IES, material) | Máx. 3 |

### 5.2 Cuándo pasa una tarjeta de una columna a otra

```{=latex}
\begin{center}
\begin{tikzpicture}[
  >={Stealth[length=1.8mm]}, font=\scriptsize,
  st/.style={draw, rounded corners=2pt, minimum height=8mm, minimum width=18.5mm, align=center, fill=white},
  fin/.style={st, double},
  blk/.style={st, fill=red!8, draw=red!60!black}
]
\node[st] (bl) {Backlog};
\node[st, right=5mm of bl] (pr) {Preparada};
\node[st, right=5mm of pr] (ec) {En curso};
\node[st, right=5mm of ec] (er) {En revisión};
\node[st, right=5mm of er] (ev) {En validación};
\node[fin, right=5mm of ev] (hc) {Hecha};
\node[blk, below=10mm of ec] (bq) {Bloqueada};
\fill (bl.west) ++(-4mm,0) circle (1pt) coordinate (ini);
\draw[->] (ini) -- (bl);
\draw[->] (bl) -- (pr);
\draw[->] (pr) -- (ec);
\draw[->] (ec) -- (er);
\draw[->] (er) -- (ev);
\draw[->] (ev) -- (hc);
\draw[->] (er.north west) to[out=120,in=60,looseness=1.6] (ec.north east);
\draw[->] (ev.north west) to[out=120,in=60,looseness=0.9] (ec.north);
\draw[->] ([xshift=-2.5mm]ec.south) -- ([xshift=-2.5mm]bq.north);
\draw[->] ([xshift=2.5mm]bq.north) -- ([xshift=2.5mm]ec.south);
\end{tikzpicture}\\[2mm]
{\scriptsize Las flechas superiores son devoluciones (revisión con cambios, prueba fallida).\\Las condiciones de cada transición se detallan en la tabla siguiente.}
\end{center}
```

| Transición | Condición para mover la tarjeta | Quién la mueve |
|------------------------|-------------------------------------------------------|---------------------|
| **Backlog -> Preparada** | Tiene descripción, etiqueta de asignatura, requisito asociado, estimación (horas o puntos), dependencias identificadas y criterio de "Hecho" definido | Responsable de la tarea con el tutor/profesor |
| **Preparada -> En curso** | El responsable ha cerrado sus tarjetas en curso anteriores o hay hueco WIP, y las dependencias previas están en *Hecha* | Responsable de la tarea |
| **En curso -> En revisión** | Entregable completado, comandos y configuración documentados en Markdown, commit subido al repositorio y checklist propio marcado | Responsable de la tarea |
| **En revisión -> En validación** | Un compañero (distinto del responsable) revisa y aprueba. Si hay cambios, la tarjeta vuelve a *En curso* con comentarios | Revisor |
| **En validación -> Hecha** | Las pruebas de aceptación se superan en el entorno real. Se adjuntan capturas o salidas de comandos como evidencia | Responsable y revisor |
| **En validación -> En curso** | Alguna prueba falla. Se anota el fallo en la tarjeta | Revisor |
| **Cualquiera -> Bloqueada** | Hay una dependencia externa que no se puede resolver en 24 h. Se anota el motivo y quién debe desbloquearla | Responsable de la tarea |
| **Bloqueada -> En curso** | El bloqueo desaparece. Si dura más de 3 días, se escala en la *daily* | Responsable de la tarea |

**Definition of Done (común a todas las tarjetas):**

- [ ] Cumple el criterio de "Hecho" de su tabla.
- [ ] Documentada paso a paso en Markdown (comandos, capturas, decisiones).
- [ ] Configuración guardada en el repositorio.
- [ ] Revisada por otro miembro del equipo.
- [ ] Probada en el entorno correspondiente, con evidencia adjunta.
- [ ] Aspectos de seguridad aplicados (requisito R5).
- [ ] Enlazada en la memoria final.

### 5.3 Plantilla de tarjeta

```markdown
### T-XXX · Título de la tarea
- **Etiquetas:** SRI · SAD
- **Fase / Sprint:** F3 / S5
- **Requisito:** R4
- **Responsable:** Nombre
- **Revisor:** Nombre
- **Estimación:** 6 h
- **Fecha límite:** 17/02/2027
- **Depende de:** T-103, T-105
- **Descripción:** ...
- **Criterios de aceptación:**
  - [ ] ...
  - [ ] ...
- **Evidencias:** (capturas, logs, enlace al commit)
- **Notas / bloqueos:** ...
```

### 5.4 Tablero Kanban de ejemplo

Cada tarjeta se muestra como **ID** + título abreviado + etiqueta de asignatura. Las dos instantáneas siguientes (inicio y final del Sprint 5) permiten ver cómo avanza el trabajo por las columnas.

```{=latex}
\begin{landscape}
```

#### Instantánea A · 08/02/2027 (inicio del Sprint 5)

```{=latex}
\begin{center}
\setlength{\tabcolsep}{3pt}
\renewcommand{\arraystretch}{1.35}
\fitwidth{%
\begin{tabular}{|p{3.15cm}|p{3.15cm}|p{3.15cm}|p{3.15cm}|p{3.15cm}|p{3.15cm}|p{3.15cm}|}
\hline
\parbox[t]{\linewidth}{\centering \scriptsize\textbf{Backlog}\\{\tiny\phantom{x}}} & \parbox[t]{\linewidth}{\centering \scriptsize\textbf{Preparada}\\{\tiny máx. 8}} & \parbox[t]{\linewidth}{\centering \scriptsize\textbf{En curso}\\{\tiny máx. 6}} & \parbox[t]{\linewidth}{\centering \scriptsize\textbf{En revisión}\\{\tiny máx. 4}} & \parbox[t]{\linewidth}{\centering \scriptsize\textbf{En validación}\\{\tiny máx. 3}} & \parbox[t]{\linewidth}{\centering \scriptsize\textbf{Hecha}\\{\tiny\phantom{x}}} & \parbox[t]{\linewidth}{\centering \scriptsize\textbf{Bloqueada}\\{\tiny máx. 3}} \\ \hline
\par\vspace{0.8mm}
\kcard{T-305}{Apache y HTTPS}{\etqs{cIAW}{IAW}\,\etqs{cSRI}{SRI}\,}{}
\kcard{T-306}{VPCs on premise}{\etqs{cSRI}{SRI}\,\etqs{cSAD}{SAD}\,}{}
\kcard{T-307}{Usuarios y roles}{\etqs{cSAD}{SAD}\,\etqs{cPIM}{PIM}\,}{}
\kcard{T-308}{MongoDB de respaldo}{\etqs{cASGBD}{ASGBD}\,\etqs{cSAD}{SAD}\,}{}
\kcard{T-309}{CRUD multi-tabla}{\etqs{cIAW}{IAW}\,\etqs{cASGBD}{ASGBD}\,}{}
\kcard{T-310}{Monitorización}{\etqs{cSRI}{SRI}\,\etqs{cPIM}{PIM}\,}{}
\kcard{T-311}{IaC}{\etqs{cPIM}{PIM}\,}{}
\kcard{T-401 a T-404}{Seguridad y pruebas}{\etqs{cSAD}{SAD}\,\etqs{cIAW}{IAW}\,}{}
\kcard{T-501 a T-505}{Documentación y entrega}{\etqs{cPIM}{PIM}\,\etqs{cING}{ING}\,\etqs{cEIE}{EIE}\,}{} & \par\vspace{0.8mm}
\kcard{T-301}{VPN}{\etqs{cSRI}{SRI}\,\etqs{cSAD}{SAD}\,}{}
\kcard{T-302}{Administración remota}{\etqs{cSRI}{SRI}\,\etqs{cSAD}{SAD}\,}{}
\kcard{T-303}{DHCP}{\etqs{cSRI}{SRI}\,}{}
\kcard{T-304}{DNS}{\etqs{cSRI}{SRI}\,}{} & \par\vspace{0.8mm}
\kcard{T-207}{Validación post-instalación}{\etqs{cPIM}{PIM}\,\etqs{cSRI}{SRI}\,}{} & \par\vspace{0.8mm}
\kcard{T-206}{Instalación en rack}{\etqs{cPIM}{PIM}\,}{} & \par\vspace{0.8mm}
\kcard{T-205}{Backups y snapshots}{\etqs{cSAD}{SAD}\,}{} & \par\vspace{0.8mm}
\kcard{T-001 a T-005}{Fase 0}{\etqs{cPIM}{PIM}\,\etqs{cEIE}{EIE}\,}{}
\kcard{T-101 a T-108}{Fase 1}{\etqs{cPIM}{PIM}\,\etqs{cSRI}{SRI}\,\etqs{cSAD}{SAD}\,\etqs{cING}{ING}\,}{}
\kcard{T-201 a T-204}{Diseño, instalación y hardening}{\etqs{cPIM}{PIM}\,\etqs{cSRI}{SRI}\,\etqs{cSAD}{SAD}\,}{} & \par\vspace{0.8mm}
{\scriptsize\itshape\color{gray}(vacía)}\par \\ \hline
\end{tabular}}
\end{center}
```

```{=latex}
\newpage
```

#### Instantánea B · 19/02/2027 (final del Sprint 5)

```{=latex}
\begin{center}
\setlength{\tabcolsep}{3pt}
\renewcommand{\arraystretch}{1.35}
\fitwidth{%
\begin{tabular}{|p{3.15cm}|p{3.15cm}|p{3.15cm}|p{3.15cm}|p{3.15cm}|p{3.15cm}|p{3.15cm}|}
\hline
\parbox[t]{\linewidth}{\centering \scriptsize\textbf{Backlog}\\{\tiny\phantom{x}}} & \parbox[t]{\linewidth}{\centering \scriptsize\textbf{Preparada}\\{\tiny máx. 8}} & \parbox[t]{\linewidth}{\centering \scriptsize\textbf{En curso}\\{\tiny máx. 6}} & \parbox[t]{\linewidth}{\centering \scriptsize\textbf{En revisión}\\{\tiny máx. 4}} & \parbox[t]{\linewidth}{\centering \scriptsize\textbf{En validación}\\{\tiny máx. 3}} & \parbox[t]{\linewidth}{\centering \scriptsize\textbf{Hecha}\\{\tiny\phantom{x}}} & \parbox[t]{\linewidth}{\centering \scriptsize\textbf{Bloqueada}\\{\tiny máx. 3}} \\ \hline
\par\vspace{0.8mm}
\kcard{T-311}{IaC}{\etqs{cPIM}{PIM}\,}{}
\kcard{T-401 a T-404}{Seguridad y pruebas}{\etqs{cSAD}{SAD}\,\etqs{cIAW}{IAW}\,}{}
\kcard{T-501 a T-505}{Documentación y entrega}{\etqs{cPIM}{PIM}\,\etqs{cING}{ING}\,\etqs{cEIE}{EIE}\,}{} & \par\vspace{0.8mm}
\kcard{T-310}{Monitorización}{\etqs{cSRI}{SRI}\,\etqs{cPIM}{PIM}\,}{} & \par\vspace{0.8mm}
\kcard{T-306}{VPCs on premise}{\etqs{cSRI}{SRI}\,\etqs{cSAD}{SAD}\,}{}
\kcard{T-309}{CRUD multi-tabla}{\etqs{cIAW}{IAW}\,\etqs{cASGBD}{ASGBD}\,}{} & \par\vspace{0.8mm}
\kcard{T-305}{Apache y HTTPS}{\etqs{cIAW}{IAW}\,\etqs{cSRI}{SRI}\,}{}
\kcard{T-307}{Usuarios y roles}{\etqs{cSAD}{SAD}\,\etqs{cPIM}{PIM}\,}{} & \par\vspace{0.8mm}
\kcard{T-304}{DNS}{\etqs{cSRI}{SRI}\,}{}
\kcard{T-303}{DHCP}{\etqs{cSRI}{SRI}\,}{} & \par\vspace{0.8mm}
\kcard{T-001 a T-005}{Fase 0}{\etqs{cPIM}{PIM}\,\etqs{cEIE}{EIE}\,}{}
\kcard{T-101 a T-108}{Fase 1}{\etqs{cPIM}{PIM}\,\etqs{cSRI}{SRI}\,\etqs{cSAD}{SAD}\,\etqs{cING}{ING}\,}{}
\kcard{T-201 a T-207}{Fase 2}{\etqs{cPIM}{PIM}\,\etqs{cSRI}{SRI}\,\etqs{cSAD}{SAD}\,}{}
\kcard{T-301}{VPN}{\etqs{cSRI}{SRI}\,\etqs{cSAD}{SAD}\,}{}
\kcard{T-302}{Administración remota}{\etqs{cSRI}{SRI}\,\etqs{cSAD}{SAD}\,}{} & \par\vspace{0.8mm}
\kcard{T-308}{MongoDB de respaldo}{\etqs{cASGBD}{ASGBD}\,\etqs{cSAD}{SAD}\,}{\par\vspace{0.7mm}{\tiny\itshape Motivo: faltan credenciales y ventana de sincronización con el MongoDB del IES}} \\ \hline
\end{tabular}}
\end{center}
```

**Lectura del tablero B:**

- Se respetan los límites WIP: 2 tarjetas en curso, 2 en revisión y 2 en validación.
- La columna *En revisión* es la que más se acerca a su límite; conviene vaciarla antes de coger tarjetas nuevas de *Preparada*.
- T-308 está bloqueada por una dependencia externa. Debe tratarse en la *daily* hasta resolverla.

```{=latex}
\end{landscape}
```

#### Recorrido de una tarjeta: T-304 (servidor DNS)

| Fecha | Movimiento | Motivo |
|--------------|---------------------------|-----------------------------------------------------------|
| 23/11/2026 | Creada en **Backlog** | Identificada durante el análisis de requisitos |
| 05/02/2027 | **Backlog -> Preparada** | Cumple la *Definition of Ready*: etiqueta, requisito R4, estimación y dependencia con T-103 |
| 11/02/2027 | **Preparada -> En curso** | Hay hueco WIP y T-103 está en *Hecha* |
| 15/02/2027 | **En curso -> En revisión** | Zona directa documentada y configuración subida al repositorio |
| 16/02/2027 | **En revisión -> En curso** | El revisor detecta que falta la zona inversa |
| 17/02/2027 | **En curso -> En revisión** | Zona inversa añadida y documentada |
| 18/02/2027 | **En revisión -> En validación** | Revisión aprobada |
| 22/02/2027 | **En validación -> Hecha** | Resolución interna y reenvío externo verificados desde dos VLAN, con evidencias adjuntas |

### 5.5 Rutina de trabajo

- **Daily (10 min):** qué hice, qué haré, qué me bloquea.
- **Revisión del sprint:** demo de lo terminado a profesor/tutor.
- **Retrospectiva (20 min):** una mejora concreta por sprint.
- **Gestión del tiempo personal:** bloques Pomodoro (25/5) y sesiones *Study with me*.
- **Métricas:** *lead time* (Backlog -> Hecha), *cycle time* (En curso -> Hecha) y tarjetas hechas por sprint.

---

## 6. Trazabilidad de requisitos

| Requisito del PIM | Tarjetas | Asignaturas |
|--------------------------------|----------------------------------------------|----------------------|
| R1 · VPN | T-301 | `SRI` · `SAD` |
| R2 · Administración remota | T-302 | `SRI` · `SAD` |
| R3 · Monitorización | T-310 | `SRI` · `PIM` |
| R4 · DHCP, DNS, Apache | T-303, T-304, T-305 | `SRI` · `IAW` |
| R5 · Securización de todas las fases | T-106, T-204, T-205, T-401 a T-404 (y la DoD) | `SAD` |
| R6 · VPCs on premise | T-103, T-105, T-201, T-306 | `SRI` · `SAD` |
| R7 · Gestión de usuarios | T-307 | `SAD` · `PIM` |
| R8 · MongoDB de respaldo del IES | T-308 | `ASGBD` · `SAD` |
| R9 · CRUD multi-tabla | T-309, T-403 | `IAW` · `ASGBD` |
| R10 · Documentación en Aules | T-001, T-108, T-501 a T-505 | `PIM` · `ING` · `EIE` |

**Carga por asignatura (nº de tarjetas con etiqueta principal):** PIM = 18 · SRI = 8 · SAD = 7 · IAW = 3 · ASGBD = 1 (más 2 compartidas) · EIE = 2 · ING = 1.

> **Observación:** PIM concentra la mayor parte de la carga y ASGBD/IAW pesan poco. Conviene, por tanto, **ampliar el CRUD (T-309)** con replicación, índices o consultas de agregación para dar más peso a esas asignaturas.

---

## 7. Riesgos principales

| Riesgo | Prob. | Impacto | Mitigación |
|------------------------------|----------|----------|--------------------------------------------------|
| Retraso en el acceso físico al CPD | Media | Alto | Tener todo validado en Proxmox virtualizado (Fase 1) y planificar T-206 con margen |
| Virtualización anidada con rendimiento limitado | Media | Medio | Reducir el nº de VMs simultáneas y usar LXC siempre que se pueda |
| Los discos o NICs no llegan a tiempo | Baja | Alto | Hacer el checklist HW (T-202) en Fase 1 y pedir el material pronto |
| Cuello de botella en revisiones | Alta | Medio | Límite WIP en *En revisión* y revisión cruzada diaria |
| Acumulación de trabajo antes de la entrega | Media | Alto | Documentar al cerrar cada tarjeta, no al final |
| Fallo en la restauración de backups | Baja | Alto | Probar la restauración en Fase 2 y repetirla en Fase 4 |

