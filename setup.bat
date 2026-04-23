@echo off
echo Setting up Quiz Video Generator...

call conda create -n quizenvck python=3.10 -y
call conda activate quizenvck

pip install --upgrade pip
pip install -r requirements.txt

conda install -c conda-forge ffmpeg -y


echo Setup complete!
echo.
echo To run the application:
echo   conda activate quizenvck
echo   streamlit run app/main.py