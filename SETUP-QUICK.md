# 🚀 Setup Rápido - NanoSynth Python Backend

## Instalación en 3 Pasos

### 1. Crear Virtual Environment

```powershell
# Windows PowerShell
cd nanosynth-python-backend
python -m venv venv
.\venv\Scripts\Activate.ps1
```

```bash
# Windows CMD
cd nanosynth-python-backend
python -m venv venv
venv\Scripts\activate.bat
```

```bash
# Linux/Mac
cd nanosynth-python-backend
python3 -m venv venv
source venv/bin/activate
```

### 2. Instalar Dependencias

```bash
# Actualizar pip
python -m pip install --upgrade pip

# Instalar dependencias principales
pip install -r requirements.txt

# Instalar dependencias de desarrollo (opcional, para tests)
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

## Iniciar Servidor

```bash
# Opción 1: Con uvicorn directamente
uvicorn app.main:app --reload --port 8000

# Opción 2: Con Python
python -m app.main
```

El servidor estará disponible en:
- **API**: http://localhost:8000
- **Swagger Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Ejecutar Tests

```bash
# Asegúrate de tener instaladas las dev dependencies
pip install -r requirements-dev.txt

# Ejecutar todos los tests
pytest

# Con coverage
pytest --cov=app --cov-report=html

# Ver reporte
# Windows: start htmlcov/index.html
# Linux/Mac: open htmlcov/index.html
```

## Solución de Problemas

### Error: "No module named 'fastapi'"
```bash
# Asegúrate de tener el virtual environment activado
# Reinstala las dependencias
pip install -r requirements.txt
```

### Error: "opencv not found"
```bash
# OpenCV puede requerir compilación
pip install opencv-python --force-reinstall
```

### Puerto 8000 ya en uso
```powershell
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

## Siguiente Paso

Una vez que el backend esté corriendo, asegúrate de que el frontend esté configurado para conectarse al puerto 8000:

```
# nanosynth-lab/.env.development
VITE_API_URL=http://localhost:8000/api
```

Luego inicia el frontend:
```bash
cd nanosynth-lab
npm run dev
```

## ✅ Verificar que Funciona

1. **Backend Health Check**: http://localhost:8000/health
2. **API Docs**: http://localhost:8000/docs
3. **Frontend**: http://localhost:8080

¡Listo! 🎉

