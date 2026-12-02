# Posibles mejoras

## Prioridad alta

1. **Definir ciudad inicial.** El país ya está decidido: España. Empezar por una sola ciudad reduce mucho el riesgo.
2. **Definir "liquidación".** Propuesta: cierre o venta de existencias con descuento y fecha límite. Sin definición, el agente no puede medirse.
3. **Definir "precisión".** Propuesta: la tienda queda en el edificio correcto en el 90 % de los casos.
4. **Probar el modelo de lenguaje antes de construir sobre él.** `IQ1_M` aparece como no recomendada. Comparar con 50 páginas etiquetadas frente a una cuantización `Q4_K_M` u otro modelo más pequeño.
5. **Validar el negocio sin DeepLab.** Una primera versión con reportes y geocodificación prueba si hay usuarios. Si no aporta precisión medible, DeepLab sobra.
6. **Revisar legalidad.** Comprobar condiciones de Google, licencia de los datos, protección de datos y responsabilidad por publicar información sobre comercios.
7. **Adoptar una licencia no comercial estándar.** El `README.md` declara el uso no comercial con texto propio. Una licencia publicada, como PolyForm Noncommercial 1.0.0, es más clara ante terceros. Conviene que la revise un profesional del derecho.
8. **Decidir si el marketing es compatible con el uso no comercial.** Las campañas y la captación de comerciantes pueden considerarse actividad comercial. Si lo son, choca con la línea 42 de la estrategia.
9. **Medir cuántas empresas en liquidación tienen tienda.** Revisar a mano 50 empresas de código 47 durante dos semanas. Si pocas tienen local abierto, la fuente aporta poco y genera trabajo de moderación.
10. **Registro de usuarios.** Hoy solo el administrador crea cuentas. Sin registro público, los reportes de usuarios no escalan.

## Prioridad media

11. **Medir la mejora de DeepLab.** Comparar el ajuste al edificio con polígonos ya publicados en OpenStreetMap. Si estos bastan en la ciudad elegida, no hace falta entrenar.
12. **Fuente de edificios alternativa.** Evaluar los edificios del Catastro de España para zonas con poca cobertura en OpenStreetMap, tras comprobar su licencia.
13. **Sustituir n8n si no aporta.** Un script programado con pocas dependencias reduce la superficie de ataque.
14. **Vigilar avisos de seguridad.** Revisar cada semana las dependencias y los avisos oficiales.
15. **Copias de seguridad cifradas.** Probar también la restauración.

## Prioridad baja

16. **Eventos en servidor.** Sustituir el sondeo de 15 segundos si el uso lo justifica.
17. **Migrar a Django 6.2.** Planificarlo tras su publicación, prevista para abril de 2027.
18. **Detección en fotos.** Permitir que el usuario aporte una foto del cartel, previa revisión.
19. **Precisar la línea 105 de la estrategia.** Redacción propuesta: "Nunca uses tablas en los markdowns; utiliza listas ordenadas".

## Fuentes consultadas el 2026-11-01

- [Descargas de Django](https://www.djangoproject.com/download/)
- [OWASP Top 10:2025](https://top10.owasp.org/2025/0x00_2025-Introduction)
- [n8n: CVE-2026-33660, Qualys](https://threatprotect.qualys.com/2026/03/30/n8n-patches-critical-remote-code-execution-vulnerability-cve-2026-33660/)
- [n8n: CVE-2025-68613, NVD](https://nvd.nist.gov/vuln/detail/CVE-2025-68613)
- [Ollama: CVE-2026-7482, Cloud Security Alliance](https://labs.cloudsecurityalliance.org/research/csa-research-note-ollama-bleeding-llama-cve-2026-7482-ai-inf)
- [LangChain y LangGraph, Cloud Security Alliance](https://labs.cloudsecurityalliance.org/research/csa-research-note-langchain-langgraph-critical-vulns-framewo/)
- [`@vitejs/plugin-rsc`, GitLab Advisory Database](https://advisories.gitlab.com/npm/@vitejs/plugin-rsc/GHSA-c6m7-q6pr-c64r/)
- [Cuantizaciones de Qwen3.6, ModelFit](https://modelfit.io/quant-compare/qwen3.6-35b-a3b/)

## Fuentes consultadas el 2026-11-03

- [openMercantil: interfaz pública y condiciones](https://openmercantil.es/api)
- [openMercantil: documentación](https://openmercantil.es/api/documentacion)
- [Boletín Oficial del Estado: datos abiertos del BORME](https://www.boe.es/datosabiertos/faq/borme.php)
- [Boletín Oficial del Estado: aviso legal y condiciones de reutilización](https://www.boe.es/informacion/aviso_legal/index.php)

**No verificado:** las condiciones de uso razonable de openMercantil, en una página aparte que no se leyó.

**No verificado:** el texto oficial de las condiciones de Google Maps Platform no pudo leerse con las herramientas disponibles.
