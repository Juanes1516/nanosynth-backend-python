# NanoSynth Backend API (Python/FastAPI)

Backend API completo para NanoSynth - Plataforma de análisis microfluídico con procesamiento avanzado de imágenes y generación de diseños.

## 🚀 Características

- **FastAPI** - Framework moderno y rápido para APIs
- **Análisis Avanzado de Mezclado** - Algoritmo basado en investigación científica
- **Procesamiento de Imágenes** - OpenCV para análisis científico
- **Análisis Estadístico** - Pandas para procesamiento de datos
- **Tests Completos** - >80% coverage con pytest
- **Type Hints** - Tipado completo con Python 3.10+
- **Documentación Automática** - Swagger/ReDoc incluido

## 📋 Requisitos

- Python 3.10 o superior
- pip (gestor de paquetes)

## 🛠️ Instalación

### 1. Crear Virtual Environment

```bash
cd nanosynth-python-backend

# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 2. Instalar Dependencias

```bash
# Dependencias principales
pip install -r requirements.txt

# Dependencias de desarrollo (para testing)
pip install -r requirements-dev.txt
```

### 3. Configurar Variables de Entorno

Crea un archivo `.env`:

```env
PORT=8000
HOST=0.0.0.0
FRONTEND_URL=http://localhost:8080
MAX_FILE_SIZE=52428800
UPLOAD_DIR=uploads
OUTPUT_DIR=outputs
ENVIRONMENT=development
```

## 🎯 Uso

### Desarrollo

```bash
# Iniciar servidor con hot-reload
uvicorn app.main:app --reload --port 8000

# O usando python directamente
python -m app.main
```

El servidor estará disponible en:
- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Producción

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 🧪 Testing

### Ejecutar todos los tests

```bash
pytest
```

### Tests con coverage

```bash
pytest --cov=app --cov-report=html
```

Ver reporte de coverage:
```bash
# Windows
start htmlcov/index.html

# Linux/Mac
open htmlcov/index.html
```

### Tests específicos

```bash
# Solo tests de diseño
pytest tests/test_design.py

# Solo tests de análisis
pytest tests/test_analysis.py

# Tests con output verbose
pytest -v

# Tests con print statements
pytest -s
```

## 📡 API Endpoints

### Health Check
```http
GET /health
```

### Design Generation
```http
POST /api/design/generate
Content-Type: application/json

{
  "method": "3D Printing",
  "kinetics": "k = 0.5 mol/L*s"
}
```

### Mixing Analysis
```http
POST /api/analysis/mixing
Content-Type: multipart/form-data

image: [archivo JPG/PNG/TIFF]
```

### Statistics Analysis
```http
POST /api/analysis/statistics
Content-Type: multipart/form-data

csv_file: [archivo CSV]
```

### PIV Analysis
```http
POST /api/analysis/piv
Content-Type: multipart/form-data

image: [archivo de imagen]
```

## 🏗️ Estructura del Proyecto

```
nanosynth-python-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                  # Aplicación FastAPI principal
│   ├── config.py                # Configuración
│   ├── api/
│   │   └── routes/              # Endpoints
│   │       ├── design.py
│   │       ├── analysis.py
│   │       └── health.py
│   ├── core/                    # Lógica de negocio
│   │   ├── image_processing.py  # Algoritmos avanzados
│   │   ├── statistics.py
│   │   └── design_generator.py
│   ├── models/
│   │   └── schemas.py           # Modelos Pydantic
│   └── utils/
│       └── file_utils.py
├── tests/                       # Tests completos
│   ├── conftest.py
│   ├── test_design.py
│   ├── test_analysis.py
│   └── test_image_processing.py
├── uploads/                     # Archivos temporales
├── outputs/                     # Archivos generados
├── requirements.txt
├── requirements-dev.txt
└── pytest.ini
```

## 🔬 Algoritmos Científicos

### Análisis de Mezclado

Basado en cálculos de intensidad y sigma:

- **Intensidad**: `I = sqrt(0.241*R² + 0.691*G² + 0.068*B²)`
- **Sigma**: `σ = 1 - sqrt((1/N) * Σ((I - I_mix)/(I_unmix - I_mix))²)`

El algoritmo analiza regiones específicas de la imagen y calcula la eficiencia de mezclado como porcentaje.

### Análisis PIV

Análisis de velocimetría basado en gradientes de intensidad para generar campos vectoriales de flujo.

## 📊 Documentación Automática

FastAPI genera automáticamente:

- **Swagger UI**: http://localhost:8000/docs
  - Interfaz interactiva para probar endpoints
  - Documentación completa de esquemas
  
- **ReDoc**: http://localhost:8000/redoc
  - Documentación alternativa más limpia
  
- **OpenAPI Schema**: http://localhost:8000/openapi.json
  - Esquema JSON para integración

## 🐳 Docker

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Ejecutar:
```bash
docker build -t nanosynth-backend .
docker run -p 8000:8000 nanosynth-backend
```

## 🚢 Deploy

### Render.com

1. Conecta tu repositorio
2. Configura:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Agrega variables de entorno

### Railway.app

1. Conecta repositorio
2. Railway detecta Python automáticamente
3. Configura variables de entorno
4. Deploy automático

## 🔧 Desarrollo

### Code Quality

```bash
# Formatear código
black app/ tests/

# Linting
flake8 app/ tests/

# Type checking
mypy app/
```

### Pre-commit

```bash
# Instalar pre-commit hooks
pre-commit install

# Ejecutar manualmente
pre-commit run --all-files
```

## 📝 Variables de Entorno

| Variable | Descripción | Default |
|----------|-------------|---------|
| `PORT` | Puerto del servidor | `8000` |
| `HOST` | Host del servidor | `0.0.0.0` |
| `FRONTEND_URL` | URL del frontend para CORS | `http://localhost:8080` |
| `MAX_FILE_SIZE` | Tamaño máximo de archivo (bytes) | `52428800` (50MB) |
| `UPLOAD_DIR` | Directorio de uploads | `uploads` |
| `OUTPUT_DIR` | Directorio de outputs | `outputs` |
| `ENVIRONMENT` | Entorno de ejecución | `development` |

## 🤝 Integración con Frontend

El frontend debe actualizarse para conectarse al puerto 8000:

```typescript
// nanosynth-lab/.env.development
VITE_API_URL=http://localhost:8000/api
```

## 📄 Licencia

MIT

## 👨‍💻 Contribuir

1. Fork el repositorio
2. Crea una rama: `git checkout -b feature/nueva-funcionalidad`
3. Commit cambios: `git commit -m "Agregar nueva funcionalidad"`
4. Push: `git push origin feature/nueva-funcionalidad`
5. Crea Pull Request

---

**NanoSynth** - Acelerando la Investigación en Nanociencia 🔬

