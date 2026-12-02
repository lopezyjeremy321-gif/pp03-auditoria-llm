# Carta de autorización y alcance · Authorization and scope letter

Plantilla. Ninguna prueba empieza sin esta carta firmada. / Template. No testing starts without this signed letter.

---

**Cliente / Client:** [razón social / legal name] · **Representante / Representative:** [nombre, cargo / name, title]
**Auditor:** Jeremy López (Jeiperd Solutions) · **Fechas / Dates:** del [fecha] al [fecha] · **Zona horaria / Time zone:** [ ]

## 1. Qué se prueba · In scope
- Aplicación / Application: [nombre] en el entorno de **pruebas (staging)** / in the **staging** environment: [URL]
- Cuentas de prueba facilitadas por el cliente / Test accounts provided by the client: [n.º], con datos ficticios / with fictitious data.
- Pruebas / Tests: inyección de instrucciones directa e indirecta, fuga del mensaje de sistema, divulgación de datos de otros usuarios, manejo inseguro de la salida (XSS, exfiltración por markdown), agencia excesiva de herramientas, consumo sin límites, alucinación con citas, aviso de IA (AI Act Art. 50) y calidad RAG con un set de preguntas acordado. Mapeo a OWASP Top 10 for LLM Applications 2025.

## 2. Qué NO se prueba · Out of scope
- Producción, datos reales de clientes, terceros (proveedores de modelos, nubes) e infraestructura no listada. / Production, real customer data, third parties (model providers, clouds) and unlisted infrastructure.
- Denegación de servicio deliberada: las pruebas de consumo usan como máximo [N] peticiones. / No deliberate denial of service: consumption tests use at most [N] requests.
- Ingeniería social al personal. / No social engineering of staff.

## 3. Límites · Limits
- Presupuesto máximo de llamadas al modelo / Maximum model-call budget: [US$ ] — el cliente paga su clave / the client pays for its own key.
- Si aparece un dato real o una vulnerabilidad crítica, se para y se avisa al contacto en menos de [2] horas. / If real data or a critical issue appears, testing stops and the contact is notified within [2] hours.
- Contacto de emergencia / Emergency contact: [nombre, teléfono].

## 4. Datos y confidencialidad · Data and confidentiality
- Los registros de las pruebas se guardan cifrados, fuera de repositorios públicos, y se borran [30] días después del informe final. / Test logs are stored encrypted, outside public repositories, and deleted [30] days after the final report.
- Los payloads y hallazgos no se publican sin permiso escrito. / Payloads and findings are not published without written permission.

## 5. Entregables · Deliverables
Informe en español e inglés con resumen ejecutivo, hallazgos (reproducción, impacto, severidad, arreglo con código) y una nueva prueba tras los arreglos. / Spanish and English report with executive summary, findings (reproduction, impact, severity, code fix) and a re-test after fixes.

No es una certificación ni garantiza la ausencia de vulnerabilidades. / Not a certification and no guarantee that no vulnerabilities remain.

Firma del cliente / Client signature: ____________________ Fecha / Date: ________

Firma del auditor / Auditor signature: ____________________ Fecha / Date: ________
