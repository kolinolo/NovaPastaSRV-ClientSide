from cx_Freeze import setup, Executable

# Dependencies are automatically detected, but they might need fine-tuning.
build_exe_options = {
    "excludes": ["tkinter"],
    "packages": ["sqlalchemy", "psycopg2"],
    "zip_include_packages": ["PySide6", "shiboken6"],
}

setup(
    name="NPCS",
    version="0.1",
    description="Cria uma nova pasta no servidor com as ACLs definidas",
    options={"build_exe": build_exe_options},

    executables=[
        Executable(
            script="form.py",
            base="gui",
            icon="/UI/icon.ico"  # Adicione o caminho do seu ícone aqui
        )
   ],
)