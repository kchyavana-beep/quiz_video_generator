@echo off
echo Setting up Quiz Video Generator...

python -m venv venvck
call venvck\Scripts\activate

pip install --upgrade pip
pip install -r requirements.txt

mkdir output\slides 2>nul
mkdir output\audio 2>nul
mkdir output\videos 2>nul
mkdir sample_data 2>nul

echo Setup complete!
echo.
echo To run the application:
echo   venvck\Scripts\activate
echo   streamlit run app/main.py
