# 🤖 AI Applied Challenge #3 — Decision Copilot

> Copiloto de decisión macroeconómica construido con Prompt Engineering estructurado, gobernanza explícita y trazabilidad completa del razonamiento.

<div align="center">

![Serie](https://img.shields.io/badge/Serie-AI%20Applied%20Challenges-blueviolet?style=for-the-badge)
![Módulo](https://img.shields.io/badge/Módulo-Prompt%20Engineering-blue?style=for-the-badge)
![Estado](https://img.shields.io/badge/Estado-Operativo-brightgreen?style=for-the-badge)
![Certificación](https://img.shields.io/badge/Google-AI%20Essentials-orange?style=for-the-badge&logo=google)
![Licencia](https://img.shields.io/badge/Licencia-MIT-yellow?style=for-the-badge)

**Autor:** Edgar Trejo

</div>

---

## 📑 Tabla de Contenidos

- [Contexto](#-contexto)
- [Objetivo](#-objetivo)
- [Prompt Engineering: Enfoque del Módulo](#-prompt-engineering-enfoque-del-módulo)
- [Dataset](#-dataset)
- [Arquitectura del Proyecto](#-arquitectura-del-proyecto)
- [Flujo del Sistema](#-flujo-del-sistema)
- [Ejecución](#-ejecución)
- [Gobernanza y Control](#-gobernanza-y-control)
- [Outputs](#-outputs)
- [Aprendizajes Clave](#-aprendizajes-clave)
- [Próximos Pasos](#-próximos-pasos)
- [Licencia](#-licencia)

---

## 🗺️ Contexto

Este proyecto es el **tercer reto** de la serie *AI Applied Challenges*, desarrollada como parte de la certificación **Google AI Essentials**, módulo *Discover the Art of Prompting*.

Cada reto de la serie construye sobre el anterior:

| Challenge | Enfoque |
|:---------:|---------|
| #1 | IA como acelerador supervisado |
| #2 | Automatización de pipeline macro (Quality Gate + Ingesta) |
| **#3** | **IA colaborando en toma de decisión estructurada** ← estás aquí |

**Progresión:** `Datos` → `Pipeline` → `Decisión`

---

## 🎯 Objetivo

Diseñar un **Copiloto de Decisión** que utilice IA bajo un marco estructurado de prompts para colaborar en la interpretación del entorno macroeconómico mensual.

El sistema está diseñado para:

- 📥 Consumir un dataset limpio con indicadores macro
- 🏗️ Construir un payload estructurado para el motor de decisión
- 🔁 Ejecutar iteraciones controladas con la IA
- 📋 Generar una recomendación argumentada y trazable
- 🗂️ Registrar todo el proceso en un log auditable
- 📄 Producir un *decision packet* ejecutivo en PDF

---

## 🧠 Prompt Engineering: Enfoque del Módulo

La IA **no improvisa**: opera bajo estructura, restricciones y supervisión humana. Este reto implementa seis principios de diseño de prompts:

| Principio | Descripción |
|-----------|-------------|
| ✅ Puntos de control | Validación del estado en cada etapa del proceso |
| ✅ Trabajo por subtareas | Descomposición del problema en pasos manejables |
| ✅ Recapitulación y redirección | El modelo verifica su avance antes de continuar |
| ✅ Separación explícita | Tarea / Contexto / Referencias claramente delimitados |
| ✅ Criterios de evaluación | La IA conoce de antemano qué se espera de su output |
| ✅ Iteración controlada | Número de ciclos acotado y supervisado |

---

## 📊 Dataset

Datos macroeconómicos mensuales de México, construidos a partir de tres fuentes oficiales:

| Variable | Fuente | Descripción |
|----------|--------|-------------|
| `inflation_yoy` | INEGI (INPC) | Inflación anual |
| `reference_rate` | Banco de México | Tasa de referencia |
| `housing_index_yoy` | SHF | Índice de precios a la vivienda (anual) |

**Frecuencia:** Mensual &nbsp;|&nbsp; **Archivo:** `data/clean/macro_monthly.csv`

---

## 🏗️ Arquitectura del Proyecto

```
003_prompt_engineering/
│
├── data/
│   └── clean/
│       └── macro_monthly.csv        ← Dataset validado
│
├── outputs/
│   ├── decision_log.json            ← Registro auditable del proceso
│   └── decision_packet.pdf          ← Documento ejecutivo de decisión
│
├── src/
│   ├── main.py                      ← Punto de entrada
│   ├── decision_engine.py           ← Motor principal de decisión
│   ├── decision_prompts.py          ← Biblioteca de prompts estructurados
│   ├── decision_runner.py           ← Orquestador de iteraciones
│   └── build_decision_packet.py     ← Generador del PDF ejecutivo
│
├── .env
└── requirements.txt
```

---

## ⚙️ Flujo del Sistema

```
  [Dataset mensual]
        ↓
  [Payload estructurado]
        ↓
  [Copiloto IA — iteraciones controladas]
        ↓
  ┌─────────────────────────────────┐
  ↓                                 ↓
decision_log.json       decision_packet.pdf
```

**Pasos del proceso:**

1. Carga y validación del dataset mensual
2. Construcción del payload estructurado
3. Ejecución del copiloto con iteraciones controladas
4. Registro del razonamiento en `decision_log.json`
5. Generación del reporte ejecutivo en `decision_packet.pdf`
6. Evaluación del estado final del sistema (`PASS / FAIL`)

---

## 🚀 Ejecución

**Requisitos previos:** configurar variables de entorno en `.env` antes de ejecutar.

Desde la raíz del proyecto:

```bash
py .\src\main.py
```

**Salida esperada:**

```
✔ PDF generado
✔ LOG generado
✔ AI status: PASS
```

---

## 🛡️ Gobernanza y Control

La IA actúa como **copiloto**, no como autoridad final. El sistema incorpora mecanismos de control explícitos:

| Mecanismo | Función |
|-----------|---------|
| Iteración limitada | Los ciclos de razonamiento están acotados |
| Supervisión humana | El humano valida y aprueba el output final |
| Registro de razonamiento | Cada paso del proceso queda documentado |
| Separación de capas | Datos, prompts y ejecución están desacoplados |
| Trazabilidad completa | El proceso de decisión es reproducible y auditable |

---

## 📦 Outputs

| Archivo | Descripción |
|---------|-------------|
| `decision_log.json` | Registro completo: prompts, respuestas e iteraciones |
| `decision_packet.pdf` | Documento ejecutivo con hallazgos y recomendación final |

---

## 💡 Aprendizajes Clave

> *"Un buen prompt no es una frase bonita: es arquitectura."*

- La **iteración controlada** mejora la consistencia del output
- Separar **contexto, tarea y criterios** reduce la ambigüedad del modelo
- La **trazabilidad** transforma a la IA en una herramienta profesional y auditable
- Los **criterios de evaluación explícitos** dentro del prompt alinean expectativas entre humano y modelo

---

## 📜 Licencia

Distribuido bajo [MIT License](LICENSE).
