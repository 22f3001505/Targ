# TARG · Recipe search and meal planning

[Run locally](#run-locally) · [API and web checks](https://github.com/22f3001505/Targ/actions/workflows/verify.yml) · [Recommendation code](FastAPI_Backend/model.py) · [Android client](targ-android)

TARG finds recipes that match a nutrition target and a list of ingredients. You can save meals to a weekly plan, track macronutrients and log water and workouts. A FastAPI service supports the web, Streamlit and Android clients.

## Recipe search

![TARG nutrition search with five recipe matches and their macronutrients](recipes.png)

This local run used a 500-calorie target and requested five results. Some dishes exceed 500 calories because the search compares nine fields together. The calorie value is a target, not an upper bound.

The hosted API is offline. Use the [local setup](#run-locally) below to try the same search.

## How a recipe matches

The [API](FastAPI_Backend/main.py) loads [50,000 recipes](Data/dataset_lite.csv) by default. It filters for recipes containing all the requested ingredients, then standardizes nine nutrition fields across those candidates. A nearest-neighbor search ranks the recipes by cosine distance from the target.

Filtering first matters. Adding an ingredient changes both the recipes in the search and the scale used to compare them. When fewer recipes match than the requested number of neighbors, the API returns `null` for `output`.

## Run locally

Use Python 3.12 and Node.js 22. The [verification script](scripts/verify_project.py) creates a temporary SQLite database and checks recipe results, account access, meal plans, workout records, water tracking and invalid inputs.

```sh
git clone https://github.com/22f3001505/Targ.git
cd Targ
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r FastAPI_Backend/requirements.txt httpx
python scripts/verify_project.py
npm --prefix Vercel_Frontend run build
python scripts/preview_web.py
```

Open [the local app](http://127.0.0.1:4173), create a test account and select **Recipes** then **Find recipes**. The [preview server](scripts/preview_web.py) serves the web client and API together. With the default settings it saves local records in `targ.db` in the repository root.

### Try the API

Check [readiness](http://127.0.0.1:4173/api/ready) and open the [interactive API reference](http://127.0.0.1:4173/api/docs). This request works without an account:

```sh
curl -fsS http://127.0.0.1:4173/api/predict/ \
  -H 'Content-Type: application/json' \
  -d '{"nutrition_input":[400,15,5,50,500,45,5,10,25],"ingredients":[],"params":{"n_neighbors":2,"return_distance":false}}'
```

Expect two recipes in `output`. The input order is **calories, fat, saturated fat, cholesterol, sodium, carbohydrates, fiber, sugar, protein**. Try adding `"chicken"` to the ingredients array and compare the results.

## Clients and deployment

From the repository root:

| Target | Build or run |
| --- | --- |
| [API only](FastAPI_Backend) | From `FastAPI_Backend`, run `python -m uvicorn main:app --host 127.0.0.1 --port 8080`. Omit the `/api` prefix in standalone mode. |
| [Web](Vercel_Frontend) | With Node.js 22, run `npm --prefix Vercel_Frontend run build`. On Vercel the [routing configuration](Vercel_Frontend/vercel.json) proxies `/api` to the hosted backend. |
| [Streamlit](Streamlit_Frontend) | Stop any local server on port 8080 and run `docker compose up --build`. [Compose](docker-compose.yml) runs Streamlit on [8501](http://localhost:8501) and the API on 8080 in separate Python environments. |
| [Android](targ-android) | Open the Kotlin project in Android Studio or run `./gradlew assembleDebug` from `targ-android` with the Android SDK installed. |
| Render | See the [deployment guide](RENDER_DEPLOYMENT.md) and [service configuration](render.yaml). |

## API reference

The service defines 26 routes. The [FastAPI handlers](FastAPI_Backend/main.py) specify the request and response types.

### Public

```text
GET    /                            Health check + version + stats
GET    /ready                       Dataset and database readiness
POST   /predict/                    ML recipe recommendation (KNN)
POST   /health/                     BMI, BMR, calorie analysis
GET    /exercises                   List exercises (filter: category, difficulty)
POST   /exercises/calories          MET-based calorie estimation
GET    /foods/search                Food nutrition search (?q=chicken)
GET    /foods/popular               Popular food items for quick lookup
```

### Accounts

```text
POST   /auth/signup                 Create account → JWT token
POST   /auth/login                  Login → JWT token
GET    /auth/me                     Get current user profile (Bearer token)
POST   /auth/refresh                Refresh current JWT token (Bearer token)
```

### User data (Bearer token required)

```text
GET    /user/health-records         Health analysis history
GET    /user/health-records/trend   BMI/weight trends for charts
GET    /user/stats                  Aggregated user statistics
POST   /user/meals                  Save a meal
GET    /user/meals                  Get saved meals
DELETE /user/meals/{meal_id}        Delete specific meal
DELETE /user/meals/clear            Clear today's tracked meals
POST   /user/workouts               Log a workout session
GET    /user/workouts               Get workout history
POST   /user/meal-plan              Save weekly meal plan
GET    /user/meal-plan              Get current meal plan
POST   /user/water                  Log water intake
PUT    /user/water                  Set/reset today's water intake
GET    /user/water                  Get today's water
```
