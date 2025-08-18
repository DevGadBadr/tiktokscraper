# TikTokScrapper

A robust, automated TikTok scraping solution designed for reliability, scalability, and ease of use.

## Key Features & Advantages

- **Automated Data Collection**: Uses Selenium and Chrome to interact with TikTok, enabling automated scraping of public data.
- **Cookie-Based Authentication**: Supports loading cookies for authenticated sessions, bypassing login restrictions.
- **Database Integration**: Connects to PostgreSQL for efficient data management, tracking, and concurrency control.
- **Concurrency & Locking**: Uses SQL row locking (`FOR UPDATE SKIP LOCKED`) to safely process multiple records in parallel, ideal for scaling.
- **Resilient & Clean**: Cleans up message logs and tracks progress, ensuring smooth long-term operation.
- **Dockerized**: Easily deployable via Docker, with all dependencies and Chrome/Chromedriver setup included.
- **Configurable**: User agent and browser options are customizable for stealth and compatibility.
- **Excel/CSV Support**: Outputs data in Excel and CSV formats for easy analysis and reporting.

## Getting Started

1. **Clone the repository**
2. **Configure your PostgreSQL database and environment variables**
3. **Add your TikTok cookies to `cookies.json`**
4. **Build and run with Docker:**
   ```bash
   docker build -t tiktokscrapper .
   docker run -v $(pwd):/TikTokScrapper tiktokscrapper
   ```
5. **Check output in `output.csv` and `tracker.xlsx`**

## Why Use TikTokScrapper?
- **Scalable for large datasets**
- **Safe for concurrent use**
- **Easy deployment and maintenance**
- **Flexible output formats**
- **Handles authentication and session management**

## Requirements
- Python 3.11+
- Docker (recommended)
- PostgreSQL database

## Maintainer
Script by Gad Badr. For support, open an issue or contact directly.
