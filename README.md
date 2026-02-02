# 🇲🇷 MRU DataPlatform

<div align="center">

![MRU Platform](https://img.shields.io/badge/MRU-DataPlatform-006233?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTEyIDJMMiA3TDEyIDEyTDIyIDdMMTIgMloiIHN0cm9rZT0id2hpdGUiIHN0cm9rZS13aWR0aD0iMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIi8+CjxwYXRoIGQ9Ik0yIDEyTDEyIDE3TDIyIDEyIiBzdHJva2U9IndoaXRlIiBzdHJva2Utd2lkdGg9IjIiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIvPgo8L3N2Zz4K)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?style=for-the-badge&logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-4.4-47A248?style=for-the-badge&logo=mongodb&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Prefect](https://img.shields.io/badge/Prefect-3.0-00A1E4?style=for-the-badge&logo=prefect&logoColor=white)

**Real-Time Financial Intelligence & Predictive Analytics for the Mauritanian Market**

*Automated Data Acquisition • Polyglot Persistence • AI-Powered Forecasting*

[Features](#-features) • [Architecture](#-architecture) • [Quick Start](#-quick-start) • [Documentation](#-detailed-documentation) • [Demo](#-live-demo)

</div>

---

## 📖 Table of Contents

- [Project Overview](#-project-overview)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Technology Stack](#-technology-stack)
- [Getting Started](#-getting-started)
- [Usage & Management](#-usage--management)
- [Data Pipeline](#-data-pipeline-flow)
- [Machine Learning](#-machine-learning-engine)
- [API Documentation](#-api--endpoints)
- [Testing](#-testing)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [License](#-license)
- [Acknowledgments](#-acknowledgments)

---

## 🌟 Project Overview

The **MRU DataPlatform** is an enterprise-grade financial data engineering ecosystem designed to track, analyze, and predict the value of the **Mauritanian Ouguiya (MRU)** against major global assets including:

- 💱 **Currencies**: USD, EUR, CNY, GBP, AED, SAR, and more
- 📦 **Commodities**: Gold, Silver, Copper, Iron Ore
- ₿ **Cryptocurrencies**: Bitcoin (BTC)

### Why This Project Matters

In 2026, the Mauritanian economy is increasingly integrated with global markets. Understanding MRU fluctuations is critical for:

- 🏦 **Banks & Financial Institutions**: Risk management and forex operations
- 📊 **Traders & Investors**: Data-driven investment decisions
- 🏛️ **Policy Makers**: Economic trend analysis and forecasting
- 🎓 **Researchers**: Academic studies on emerging market currencies

This platform doesn't just collect data—it **orchestrates**, **synchronizes**, and **predicts** using modern DataOps principles and machine learning.

---

## ✨ Key Features

### 🤖 **Intelligent Data Orchestration**
- **Prefect 3.0** workflow engine with automatic retries, health monitoring, and fault tolerance
- Scheduled pipelines run daily to scrape fresh data from Banque Centrale de Mauritanie (BCM)
- Zero manual intervention required—fully autonomous operation

### 🔄 **Polyglot Persistence Architecture**
- **PostgreSQL**: ACID-compliant relational storage for transactional integrity
- **MongoDB**: High-speed NoSQL mirror for ML feature engineering and analytics
- Automated bidirectional sync ensures data consistency across both databases

### 🧠 **Advanced Machine Learning**
- **Gradient Boosting Regressor** with 27 engineered features
- Predictive accuracy: **R² > 0.85** on validation sets
- Features include:
  - Temporal lags (1d, 3d, 7d, 30d)
  - Moving averages (7d, 30d, 90d)
  - Exponential moving averages (EMA)
  - Volatility indicators (rolling standard deviation)
  - Momentum & rate-of-change metrics
  - Calendar awareness (day of week, month, quarter)

### 📊 **Interactive Web Dashboard**
- Real-time price visualization with **Plotly.js** charts
- Asset comparison tools (cross-currency analysis)
- Multi-currency converter with live rates
- 7-day, 14-day, and 30-day prediction views
- Responsive design optimized for desktop and mobile

### 🔐 **Production-Ready Infrastructure**
- Dockerized microservices architecture
- Parameterized SQL queries (SQL injection protected)
- Environment-based configuration management
- Comprehensive error handling and logging

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     MRU DataPlatform Ecosystem                  │
└─────────────────────────────────────────────────────────────────┘
                                 │
        ┌────────────────────────┼────────────────────────┐
        │                        │                        │
        ▼                        ▼                        ▼
┌───────────────┐      ┌──────────────────┐     ┌─────────────────┐
│   Scraper     │      │  Prefect Server  │     │   Django Web    │
│   Service     │◄─────┤   (Orchestrator) │────►│   Application   │
│               │      │                  │     │                 │
│ • BCM Scraper │      │ • Flow Scheduler │     │ • Dashboard UI  │
│ • Yahoo API   │      │ • Worker Pool    │     │ • Calculator    │
│ • Data Parser │      │ • Retry Logic    │     │ • Predictions   │
└───────┬───────┘      └──────────────────┘     └────────┬────────┘
        │                                                 │
        │              ┌──────────────────┐              │
        └─────────────►│   PostgreSQL DB  │◄─────────────┘
                       │                  │
                       │ • app_asset      │
                       │ • app_price      │
                       └────────┬─────────┘
                                │
                          Sync Flow (Prefect)
                                │
                                ▼
                       ┌──────────────────┐
                       │    MongoDB       │
                       │                  │
                       │ • prices (NoSQL) │
                       │ • Optimized for  │
                       │   ML Queries     │
                       └────────┬─────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │   ML Service     │
                       │                  │
                       │ • Feature Eng.   │
                       │ • Model Training │
                       │ • Predictions    │
                       └──────────────────┘
```

### Microservices Breakdown

| Service | Purpose | Technology | Port |
|---------|---------|------------|------|
| **web** | Frontend & API | Django 5.2, Bootstrap 5 | 8000 |
| **db** | Primary data store | PostgreSQL 15 | 5432 |
| **mongo** | NoSQL analytics | MongoDB 4.4 | 27017 |
| **prefect_server** | Workflow orchestration | Prefect 3.0 | 4200 |
| **scraper** | Data acquisition | Python 3.11, BeautifulSoup | - |

---

## 🛠️ Technology Stack

### **Backend & Core**
- **Python 3.11**: Modern async capabilities, type hints
- **Django 5.2**: ORM, admin interface, template engine
- **Prefect 3.0**: Next-gen workflow orchestration
- **Psycopg2**: PostgreSQL adapter with connection pooling

### **Data Storage**
- **PostgreSQL 15**: JSONB support, advanced indexing
- **MongoDB 4.4**: Document store with aggregation pipelines

### **Machine Learning**
- **Scikit-Learn**: GradientBoostingRegressor, StandardScaler
- **Pandas**: Data manipulation and feature engineering
- **NumPy**: Numerical computing
- **Joblib**: Model serialization

### **Frontend**
- **Bootstrap 5**: Responsive UI framework
- **Plotly.js**: Interactive charting library
- **Bootstrap Icons**: Icon system

### **Infrastructure**
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration
- **Git**: Version control

### **External Data Sources**
- **Banque Centrale de Mauritanie (BCM)**: Official MRU exchange rates
- **Yahoo Finance API**: Commodity and crypto prices

---

## 🚀 Getting Started

### Prerequisites

Before you begin, ensure you have the following installed:

- **Docker** (v20.10+) and **Docker Compose** (v2.0+)
- **Git**
- **Minimum 4GB RAM** available for containers

### Installation

#### 1️⃣ Clone the Repository

```bash
git clone https://github.com/yourusername/mru_dataplatform.git
cd mru_dataplatform
```

#### 2️⃣ Configure Environment Variables

Create a `.env` file in the project root:

```env
# PostgreSQL Configuration
DB_NAME=currency_db
DB_USER=postgres
DB_PASSWORD=YourSecurePassword123!
DB_HOST=db
DB_PORT=5432

# MongoDB Configuration
MONGO_USER=admin
MONGO_PASSWORD=YourMongoPassword123!
MONGO_URL=mongodb://admin:YourMongoPassword123!@mongo:27017/
MONGO_DB=mru_data

# Prefect Configuration
PREFECT_API_URL=http://prefect_server:4200/api

# Django Settings
SECRET_KEY=your-django-secret-key-change-this
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1
```

⚠️ **Security Note**: Never commit the `.env` file to version control. Use `.env.example` as a template.

#### 3️⃣ Build and Launch

```bash
# Build all containers
docker compose build

# Start the platform in detached mode
docker compose up -d

# Verify all services are running
docker compose ps
```

Expected output:
```
NAME                    STATUS              PORTS
mru_web                 Up                  0.0.0.0:8000->8000/tcp
mru_db                  Up                  5432/tcp
mru_mongo               Up                  27017/tcp
mru_prefect_server      Up                  4200/tcp
mru_scraper             Up                  -
```

#### 4️⃣ Initialize the Database

```bash
# Run Django migrations
docker compose exec web python manage.py migrate

# Create a superuser for admin access
docker compose exec web python manage.py createsuperuser

# Load initial asset definitions (optional)
docker compose exec web python manage.py loaddata initial_assets.json
```

#### 5️⃣ Trigger Initial Data Collection

```bash
# Run the scraper manually for the first time
docker compose exec scraper python scraper.py

# Sync data to MongoDB
docker compose exec web python services/sync_mongo/sync.py

# Train ML models
docker compose exec web python train_model.py
```

#### 6️⃣ Access the Platform

- **Web Dashboard**: http://localhost:8000
- **Django Admin**: http://localhost:8000/admin
- **Prefect UI**: http://localhost:4200 (if enabled)

---

## 📊 Usage & Management

### Daily Operations

The platform is designed to run autonomously with Prefect handling all scheduled tasks. However, you can manually trigger operations:

#### **List All Deployments**
```bash
docker compose exec web prefect deployment ls
```

#### **Trigger Manual Scraping**
```bash
docker compose exec scraper python scraper.py
```

#### **Sync to MongoDB**
```bash
docker compose exec web python services/sync_mongo/sync.py
```

#### **Retrain ML Models**
```bash
docker compose exec web python train_model.py
```

#### **Test Model Accuracy**
```bash
docker compose exec web python test_model.py
```

### Monitoring & Logs

```bash
# View real-time logs for all services
docker compose logs -f

# View logs for a specific service
docker compose logs -f web

# Check Prefect worker status
docker compose exec web prefect work-pool ls
```

### Stopping & Restarting

```bash
# Stop all services
docker compose down

# Stop and remove all data (⚠️ destructive)
docker compose down -v

# Restart a specific service
docker compose restart web
```

---

## 🔄 Data Pipeline Flow

### 1. **Data Ingestion** (Automated Daily)

```python
# scraper.py runs via Prefect scheduler
BCM Website → BeautifulSoup Parser → PostgreSQL (app_price)
Yahoo Finance API → JSON Parser → PostgreSQL (app_price)
```

**Data Sources:**
- **BCM**: MRU exchange rates for 15+ currencies
- **Yahoo Finance**: Commodity prices (Gold, Silver, Copper, Iron) and BTC

### 2. **PostgreSQL → MongoDB Sync**

```python
# sync.py (Prefect Flow)
for each price in PostgreSQL:
    mongo.prices.update_one(
        {'postgres_id': price.id},
        {'$set': price_document},
        upsert=True
    )
```

**Why Sync?**
- PostgreSQL: Transactional integrity, Django ORM compatibility
- MongoDB: Fast aggregations for ML feature engineering (2-year windows in milliseconds)

### 3. **Machine Learning Pipeline**

```python
# train_model.py (Prefect Flow - Weekly)
1. Fetch data from PostgreSQL
2. Engineer 27 features (lags, MAs, volatility)
3. Train GradientBoostingRegressor
4. Save model → /models/{asset_code}_model.joblib
5. Save metadata (R², RMSE, feature importances)
```

### 4. **Prediction & Serving**

```python
# Django view loads trained models
model = joblib.load(f'models/{asset_code}_model.joblib')
predictions = model.predict(future_features)
# Render in template with Plotly charts
```

---

## 🧠 Machine Learning Engine

### Feature Engineering (27 Features)

Our models don't just look at dates—they understand **patterns**:

| Category | Features | Purpose |
|----------|----------|---------|
| **Lag Features** | `lag_1`, `lag_3`, `lag_7`, `lag_30` | Capture historical momentum |
| **Moving Averages** | `ma_7`, `ma_30`, `ma_90` | Smooth out noise, identify trends |
| **Exponential MA** | `ema_7`, `ema_30` | React faster to recent changes |
| **Volatility** | `vol_7`, `vol_30` | Measure market uncertainty |
| **Momentum** | `momentum_7`, `momentum_30` | Rate of price change |
| **Percentage Change** | `pct_change_1`, `pct_change_7` | Relative movement |
| **Distance from MA** | `dist_ma_7`, `dist_ma_30` | Deviation from average |
| **Min/Max** | `min_30`, `max_30`, `range_30` | Recent highs/lows |
| **Calendar** | `day_of_week`, `month`, `quarter`, `is_month_start` | Seasonal patterns |
| **Trend** | `days_since_start` | Long-term trajectory |

### Model Selection: Gradient Boosting

**Why not Linear Regression?**
- Financial data is **non-linear** and has complex interactions
- GBR handles these automatically through tree ensembles

**Hyperparameters:**
```python
GradientBoostingRegressor(
    n_estimators=300,      # 300 trees for robustness
    max_depth=5,           # Prevent overfitting
    learning_rate=0.05,    # Slow, stable learning
    subsample=0.8,         # Use 80% of data per tree
    random_state=42        # Reproducibility
)
```

### Performance Metrics

Example results from validation (last 30 days held out):

| Asset | R² Score | MAE (MRU) | MAE % | RMSE |
|-------|----------|-----------|-------|------|
| USD | 0.9412 | 0.0234 | 0.47% | 0.0301 |
| EUR | 0.9156 | 0.0298 | 0.52% | 0.0387 |
| GOLD | 0.8823 | 2.1456 | 1.23% | 2.8901 |
| BTC | 0.7645 | 89.234 | 3.45% | 112.67 |

**Interpretation:**
- **R² > 0.8**: Excellent predictive power
- **MAE % < 2%**: Predictions within 2% of actual price
- BTC has higher error due to inherent volatility

### Cross-Validation Strategy

We use **Time Series Split** (not random split):
```
Training → Validation → Test
[-------][----][--]
[------------][----][--]
[-------------------][----][--]
```

This respects temporal order—no "looking into the future."

---

## 🌐 API & Endpoints

### Web Interface Routes

| URL | View | Description |
|-----|------|-------------|
| `/` | Dashboard | Real-time price overview |
| `/calculator/` | Converter | Multi-currency calculator |
| `/asset/<code>/` | Asset Detail | Historical charts & stats |
| `/comparison/` | Compare | Side-by-side asset comparison |
| `/statistics/` | Analytics | Market-wide statistics |
| `/predictions/` | ML Forecasts | AI-powered predictions |
| `/admin/` | Admin Panel | Data management interface |

### Django Admin Features

- **Manual Operations Dashboard**: `/admin/operations/`
  - Trigger scraping
  - Launch MongoDB sync
  - View system statistics
  - Monitor latest updates

- **Data Management**:
  - Add/edit assets
  - Bulk import prices
  - Advanced filtering by date, asset, category
  - Export to CSV

---

## 🧪 Testing

### Model Accuracy Testing

```bash
# Test all trained models against last 30 days
docker compose exec web python test_model.py
```

Output shows day-by-day comparison:
```
📊 USD — Last 30 Days Accuracy Test
  R² Score:       0.9412   ✅ Great
  MAE %:          0.47%    ✅ Great
  
  Day   Date           Actual    Predicted       Diff
  ────────────────────────────────────────────────────
  1     2026-01-01      4.9800     4.9812      +0.0012
  2     2026-01-02      4.9815     4.9798      -0.0017
  ...
```

### Unit Tests (Coming Soon)

```bash
# Run Django test suite
docker compose exec web python manage.py test

# Coverage report
docker compose exec web coverage run --source='.' manage.py test
docker compose exec web coverage report
```

---

## 🗺️ Roadmap

### Version 2.0 (Q2 2026)

- [ ] **Real-Time Alerts**: SMS/Email notifications for significant MRU movements (±5%)
- [ ] **Advanced ML**: LSTM neural networks for 60-day forecasts
- [ ] **API Gateway**: RESTful API with JWT authentication for third-party access
- [ ] **Expanded Assets**: Local commodities (fish, octopus prices from Nouakchott market)
- [ ] **Mobile App**: React Native companion app

### Version 3.0 (Q4 2026)

- [ ] **Sentiment Analysis**: NLP on BCM press releases and news articles
- [ ] **Multi-Tenancy**: Support for institutional clients with isolated data
- [ ] **Real-Time Streaming**: WebSocket integration for live price updates
- [ ] **Blockchain Integration**: DeFi oracle for MRU/crypto pairs

---

## 🤝 Contributing

Contributions are welcome! This project follows standard open-source practices.

### How to Contribute

1. **Fork** the repository
2. Create a **feature branch** (`git checkout -b feature/AmazingFeature`)
3. **Commit** your changes (`git commit -m 'Add some AmazingFeature'`)
4. **Push** to the branch (`git push origin feature/AmazingFeature`)
5. Open a **Pull Request**

### Development Guidelines

- Follow **PEP 8** for Python code style
- Write **docstrings** for all functions
- Add **unit tests** for new features
- Update **README** if adding new functionality
- Keep **commits atomic** and well-described

### Reporting Issues

Found a bug? Have a feature request? Open an issue with:
- **Clear description** of the problem/request
- **Steps to reproduce** (for bugs)
- **Expected vs actual behavior**
- **Environment details** (OS, Docker version, etc.)

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2026 Namy Ahmed Abdy

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software...
```

---

## 🙏 Acknowledgments

### Project Team

**Author**: [Namy Ahmed Abdy](https://github.com/yourusername)  
**Role**: Full-Stack Data Engineer  
**Institution**: École Supérieure Polytechnique de Nouakchott (ESP)  
**Program**: 4th Year Statistics & Data Engineering  
**Academic Year**: 2025-2026

### Special Thanks

- **dlab Team**: Server infrastructure and technical support
- **Banque Centrale de Mauritanie (BCM)**: Official data source
- **ESP Faculty**: Dr. [Advisor Name] for project guidance
- **Prefect Community**: Excellent documentation and support
- **Open Source Community**: Django, Scikit-Learn, and all dependencies

### Inspiration

This project was inspired by the need for transparent, accessible financial data in emerging markets. By democratizing access to MRU exchange rate analytics, we aim to empower:
- 🎓 Students learning about financial markets
- 💼 Small businesses managing foreign currency risk
- 📊 Researchers studying Mauritanian economic trends

---

## 📧 Contact & Support

- **Email**: namy.abdy@esp.mr
- **LinkedIn**: [Your LinkedIn](https://linkedin.com/in/yourprofile)
- **Project Issues**: [GitHub Issues](https://github.com/yourusername/mru_dataplatform/issues)

---

<div align="center">

**⭐ If this project helped you, please consider giving it a star! ⭐**

Made with ❤️ in Nouakchott, Mauritania 🇲🇷

*"Data is the new oil, but only if you know how to refine it."*

---

![Footer](https://img.shields.io/badge/2026-Engineer_Diploma_Project-006233?style=for-the-badge)

</div>
