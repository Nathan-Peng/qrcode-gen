@echo off
rmdir /s /q dist build
del /f /s *.egg-info
python -m build
dir dist
twine check dist/*
twine upload --repository testpypi dist/*