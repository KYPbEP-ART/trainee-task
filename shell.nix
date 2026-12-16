{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  name = "pulsea-trainee-env";
  
  buildInputs = [
    pkgs.python311
    pkgs.python311Packages.fastapi
    pkgs.python311Packages.uvicorn
    pkgs.python311Packages.sqlalchemy
    pkgs.python311Packages.pydantic
    pkgs.python311Packages.pytest
    pkgs.python311Packages.httpx  # Нужен для асинхронного тестирования FastAPI (TestClient)
    pkgs.python311Packages.ruff   # Для форматирования и линтинга (бонус к качеству кода)
  ];

  shellHook = ''
    echo "🚀 Pulsea Trainee Environment Ready!"
    echo "Python version: $(python --version)"
    echo ""
    echo "Полезные команды:"
    echo "  uvicorn main:app --reload   # Запуск сервера"
    echo "  pytest                      # Запуск тестов"
    echo "  ruff format .               # Форматирование кода"
    echo "  ruff check .                # Проверка кода на ошибки"
  '';
}