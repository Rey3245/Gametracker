Instalación:
1) cd backend && cp .env.example .env  (pon tu MONGO_URL Atlas y DB_NAME)
   pip install -r requirements.txt
   uvicorn server:app --reload --port 8001
2) cd ../frontend && cp .env.example .env  (ajusta REACT_APP_BACKEND_URL)
   yarn && yarn start
