# Galería Architectures

Ejecuta estos comandos desde la raíz de impress en el Mac, con draw.io instalado y Pillow y boto3 en .venv. El primer comando solo exporta. Revisa el PNG en artifacts/architecture-exports antes de publicar. Comprueba que no muestra identificadores privados ni información interna.

```sh
.venv/bin/python scripts/architectures/publish.py frontend/impress/architectures/diagrams/AI_Architectures.drawio --page 1
.venv/bin/python scripts/architectures/publish.py artifacts/architecture-exports/AI_Architectures.png --category mlops --case skin-cancer --name Feature-Processing --description 'Process features with Spark, validate data quality and publish to SageMaker Feature Store.' --publish
```

Para publicar directamente desde draw.io añade --publish al comando de exportación, con la categoría, caso y nombre deseados. Usa --page 2 para la segunda pestaña. La combinación categoría/caso/nombre determina qué imagen se sustituye. Usa un nombre distinto para añadir una arquitectura. Sin archivos explícitos el script procesa la primera página de cada .drawio de la carpeta.

- Categorías: mlops, generative-ai, devops, networking, security, data, cloud.
- Casos opcionales: brar, skin-cancer, kit-digital, hackathon, checkmk, aws-config-banking, packer-red-hat-ami, sap-sales-forecast, serverless-landing-zone, hybrid-data-lake, pharma-forecasting.
- S3 directo: s3://xs-tf-euw1-saga-training-artifacts-df-dev/use_cases/brar/images/architectures/<categoría>/<caso opcional>/<nombre>.png
- PNG, JPEG o WebP hasta 30 MiB y 40 megapíxeles. Metadatos S3 opcionales title y description en ASCII.
- La Lambda impress-brar-architectures regenera el catálogo y las vistas WebP al crear, reemplazar o borrar imágenes en S3. Recarga la portada tras unos segundos. Borrar el original retira la tarjeta, pero las versiones WebP antiguas permanecen en images/architecture-gallery/ y pueden seguir disponibles mediante URL directa.
- Mantén los .drawio locales. Evita sincronizar toda la carpeta frontend/impress con S3.

## Actualización de Lambda

Desde la raíz, con un directorio temporal nuevo y Python 3.12:

```sh
build=$(mktemp -d)
python3.12 -m pip install --target "$build/pkg" --platform manylinux2014_x86_64 --only-binary=:all: --implementation cp --python-version 3.12 Pillow==12.2.0
cp scripts/architectures/gallery.py "$build/pkg/"
(cd "$build/pkg" && zip -qr ../function.zip . -x '*__pycache__*')
.venv/bin/python scripts/architectures/deploy.py "$build/function.zip"
```
