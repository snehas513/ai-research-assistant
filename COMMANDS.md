# AI Research Assistant – Commands

## 1. Docker

Start services:
```bash
docker compose up -d
```

Stop services:
```bash
docker compose down
```

View logs:
```bash
docker compose logs -f backend
```

Restart backend:
```bash
docker compose restart backend
```

## 2. Backend

Check Python syntax:
```bash
docker compose exec backend python -m compileall -q app
```

Run migrations:
```bash
docker compose exec backend alembic upgrade head
```

Check migration status:
```bash
docker compose exec backend alembic current
```

## 3. Database

Connect to PostgreSQL:
```bash
docker exec -it ai_research_postgres psql -U postgres -d ai_research_assistant
```

List tables:
```sql
\dt
```

Exit:
```sql
\q
```

## 4. API

Swagger documentation:
```text
http://localhost:8000/docs
```

Health check:
```text
http://localhost:8000/health
```

## 5. Flutter

Run Android app:
```bash
cd frontend
flutter run
```

Check code:
```bash
flutter analyze
```

Run tests:
```bash
flutter test
```

List connected devices:
```bash
flutter devices
```

List available emulators:
```bash
flutter emulators
```

Launch Pixel 8 emulator:
```bash
flutter emulators --launch Pixel_8
```

Check Android devices using ADB:
```bash
adb devices
```

Run app on a specific emulator:
```bash
flutter run -d emulator-5554
```

Check Flutter Syntax:
```bash
dart format lib/main.dart
```
