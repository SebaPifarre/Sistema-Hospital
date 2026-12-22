from src.web import create_app

# punto de entrada en producción (Vercel, ver [tool.vercel] en pyproject.toml)
app = create_app('production')
