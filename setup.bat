@echo off
echo Setting up Quiz Video Generator...

python -m venv agastya_venv
call agastya_venv\Scripts\activate

pip install --upgrade pip
pip install -r requirements.txt

mkdir output\slides 2>nul
mkdir output\audio 2>nul
mkdir output\videos 2>nul
mkdir sample_data 2>nul

echo Setup complete!
echo.
echo To run the application:
echo   agastya_venv\Scripts\activate
echo   streamlit run app/main.py
