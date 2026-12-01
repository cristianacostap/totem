# Contribuir

Este repositorio usa `main` como rama protegida: todos los cambios entran por Pull Request.

- Hace falta **una aprobación** para mergear.
- Los PR creados por el dueño del repositorio se aprueban automáticamente con un workflow de
  GitHub Actions; los PR de otras personas los revisa el dueño.
- Antes de abrir un PR, correr las pruebas:

  ```bash
  python3 -m venv .venv
  .venv/bin/pip install -r requirements.txt
  .venv/bin/python -m unittest discover -s test -p 'test_*.py'
  ```

- No subir claves, tokens, archivos `config.yaml`, `.env` ni datos de menores. El perfil, las
  claves y la configuración del tótem viven fuera del repositorio.
- Para cambios de interfaz, revisar 1600×900 y 1366×768.
