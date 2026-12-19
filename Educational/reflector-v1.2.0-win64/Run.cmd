@echo off
pushd "%~dp0"
python -B offset_dual_reflector_gui.py
if errorlevel 1 pause
popd
