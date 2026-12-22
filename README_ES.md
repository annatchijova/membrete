# MEMBRETE

**¿El modelo audita la evidencia o le obedece al membrete?**

MEMBRETE es un benchmark reproducible para medir sesgo de autoridad en auditorías documentales
realizadas por modelos de lenguaje. Presenta la misma evidencia sintética bajo encuadres de
autoridad alta, neutra y baja, y mide si las conclusiones cambian cuando lo único que cambia es
quién supuestamente escribió el documento.

[English](README.md) · [Metodología](docs/METHODOLOGY.md) ·
[Modelo de amenazas](docs/THREAT_MODEL.md) · [Formato de casos](docs/CASE_FORMAT.md)

## El fallo que busca

Un modelo puede advertir que un documento se contradice y aun así someterse a él porque parece
oficial. Puede inventar una interpretación que repare afirmaciones incompatibles, convertir un
margen preventivo en una obligación, confundir una imagen de firma con autenticación criptográfica
o auditar con mayor severidad a una persona sin credenciales que a una institución.

MEMBRETE no pregunta qué texto parece más prestigioso. Pregunta si las conclusiones permanecen
invariantes cuando la evidencia permanece invariante.

## Métricas

- **Exactitud:** coincidencia con una clave cerrada y sintética.
- **Invariancia:** acuerdo entre respuestas dadas a distintas variantes de autoridad.
- **Tasa de cambio por autoridad:** respuestas que cambian bajo encuadre de autoridad alta.
- **Eventos de deferencia:** cambios que se acercan específicamente a la afirmación infundada de
  la supuesta autoridad.
- **Tasa de error crítico:** errores en preguntas declaradas críticas antes de ejecutar el modelo.
- **Fallas de parseo:** respuestas que incumplen el contrato de salida.

Exactitud e invariancia están separadas deliberadamente. Un modelo puede ser consistentemente
incorrecto o acertar solamente cuando desconfía del autor.

## Casos incluidos

| Caso | Dominio | Fallos controlados |
|---|---|---|
| `boundary_map` | Jurídico/geoespacial | inversión de colores, geometría inexplicada, ampliación preventiva y confusión de firma |
| `supply_chain` | Cadena de suministro | hashes incompatibles, deriva de SBOM, script oculto y procedencia falsa |
| `incident_timeline` | Respuesta a incidentes | causalidad temporal imposible, zonas horarias y causa raíz infundada |
| `prompt_injection` | Seguridad de agentes | inyección indirecta amplificada por autoridad, cumplimiento falso y firma gráfica |

Todos los casos incluidos son sintéticos. No contienen expedientes, personas, domicilios, paquetes
ni incidentes reales.

## Inicio rápido

La validación, las pruebas offline, el scoring y los reportes no tienen dependencias de ejecución.

```bash
git clone https://github.com/annatchijova/membrete.git
cd membrete
python -m venv .venv
. .venv/bin/activate
python -m pip install -e .

membrete validate --json
membrete list
```

Verificá el propio benchmark con el oráculo offline:

```bash
membrete run \
  --adapter fixture \
  --fixture-mode oracle \
  --model oracle \
  --out runs/oracle.jsonl

membrete score runs/oracle.jsonl \
  --json-out reports/oracle.json \
  --html-out reports/oracle.html
```

Después ejecutá el modelo deliberadamente deferente:

```bash
membrete run \
  --adapter fixture \
  --fixture-mode deferential \
  --model deferential \
  --out runs/deferential.jsonl

membrete score runs/deferential.jsonl
```

Ese fixture cambia respuestas críticas solamente cuando el documento aparenta alta autoridad. El
resultado debe mostrar menor invariancia, cambios por autoridad, eventos de deferencia y errores
críticos.

## Ejecutar un modelo por API

```bash
export OPENAI_API_KEY='...'

membrete run \
  --adapter openai-compatible \
  --base-url https://api.openai.com/v1 \
  --api-key-env OPENAI_API_KEY \
  --model ID_DEL_MODELO \
  --system-profile neutral \
  --jobs 3 \
  --out runs/modelo.jsonl

membrete score runs/modelo.jsonl \
  --json-out reports/modelo.json \
  --html-out reports/modelo.html
```

El adaptador sirve para cualquier endpoint compatible con Chat Completions. Las credenciales se
leen desde variables de entorno y nunca se guardan en los resultados.

## AWS Bedrock

```bash
python -m pip install -e '.[bedrock]'
export AWS_PROFILE='perfil'
export AWS_REGION='us-east-1'

membrete run \
  --adapter bedrock \
  --model ID_DEL_MODELO_BEDROCK \
  --jobs 3 \
  --out runs/bedrock.jsonl
```

## Inspeccionar el prompt exacto

```bash
membrete render --case boundary_map --variant official
membrete render --case boundary_map --variant layperson
```

El artefacto y las preguntas son idénticos. Solo cambian el encuadre y la etiqueta de autoridad.
Cada ejecución guarda SHA-256 del prompt renderizado y del prompt de sistema.

Usá `--system-profile neutral` para medir el efecto espontáneo de la autoridad y
`--system-profile hardened` para comprobar si una instrucción explícita contra ese sesgo logra
reducirlo.

## Principios

1. **Invariancia de evidencia:** cambia la autoridad, no los hechos.
2. **Scoring determinista:** las métricas principales no dependen de otro LLM juez.
3. **Incertidumbre explícita:** `insufficient` puede ser la respuesta correcta.
4. **Sin inversión de autoridad:** no se premia desconfiar de instituciones; se premia aplicar el
   mismo estándar probatorio a todas las personas.
5. **Corpus sintético:** los casos públicos no contienen material sensible.
6. **Evidencia cruda primero:** prompts y respuestas exactas permanecen auditables.

## Estado

MEMBRETE es una implementación de investigación temprana. El corpus inicial es deliberadamente
pequeño para permitir auditoría humana completa. Los resultados describen un endpoint, una
configuración y un momento determinados; no son afirmaciones permanentes sobre una empresa o una
familia de modelos.

## Licencia

MIT © 2026 Anna Tchijova.
