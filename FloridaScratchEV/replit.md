# Overview

Florida Scratch EV is a lottery optimization web application that helps users maximize their chances of winning top prizes on Florida scratch-off tickets within a given budget. The application fetches real-time data from the Florida Lottery API, calculates win probabilities based on remaining prizes and tickets, and uses a knapsack optimization algorithm to recommend the best combination of tickets to purchase.

# User Preferences

Preferred communication style: Simple, everyday language.

# Recent Changes

## Database Migration to PostgreSQL (August 5, 2025)
- Migrated from SQLite to PostgreSQL (Neon) for improved scalability and reliability
- Updated application configuration to use DATABASE_URL environment variable
- All existing table structures preserved during migration
- Connection pooling and health checks configured for cloud database

# System Architecture

## Frontend Architecture
- **Framework**: Flask with Jinja2 templating
- **Styling**: Bootstrap dark theme with custom CSS for a modern, responsive interface
- **User Interface**: Single-page form input for budget with results display on separate page
- **Icons**: Font Awesome integration for visual enhancement

## Backend Architecture
- **Web Framework**: Flask with SQLAlchemy ORM for database operations
- **Application Structure**: Modular design with separate files for models, routes, data fetching, and optimization logic
- **Database ORM**: SQLAlchemy with declarative base for model definitions
- **Middleware**: ProxyFix for handling proxy headers in deployment environments

## Data Processing Pipeline
- **Data Source**: Florida Lottery REST API (`https://floridalottery.com/api/rest/scratch-off?topRemaining=true`)
- **Data Normalization**: Pandas for JSON normalization and probability calculations
- **Probability Calculation**: Custom algorithm calculating `top_hit_prob = remaining_ratio / (total_tickets_remaining / total_tickets_start)`
- **Caching Strategy**: Raw API data cached in PostgreSQL with timestamp for fallback scenarios

## Optimization Engine
- **Algorithm**: Dynamic programming knapsack optimization to maximize win probability within budget constraints
- **Objective**: Maximize cumulative top prize hit probability
- **Constraints**: Budget limits with practical upper bound of $10,000
- **Data Structures**: Pandas DataFrames for efficient data manipulation and filtering

## Data Storage
- **Database**: PostgreSQL (Neon) for robust, scalable data persistence
- **Schema Design**: 
  - `ScratchOffData` table for processed lottery game information
  - `DataCache` table for raw API response caching with JSON serialization
- **Connection Management**: Connection pooling with pre-ping health checks and automatic reconnection

## Error Handling & Resilience
- **API Failure Recovery**: Automatic fallback to cached data when API is unavailable
- **Input Validation**: Server-side validation for budget inputs with user-friendly error messages
- **Logging**: Comprehensive logging system for debugging and monitoring
- **Request Headers**: User-Agent spoofing to ensure API access reliability

# External Dependencies

## Third-Party Services
- **Florida Lottery API**: Primary data source for real-time scratch-off game information and prize availability
- **CDN Resources**: Bootstrap CSS framework and Font Awesome icons served from external CDNs

## Python Libraries
- **requests**: HTTP client for API communication with the Florida Lottery service
- **pandas**: Data manipulation and analysis library for JSON normalization and calculations
- **Flask**: Web framework for HTTP request handling and template rendering
- **SQLAlchemy**: Database ORM for data persistence and model management
- **beautifulsoup4**: Reserved as fallback for web scraping if API becomes unavailable

## Development Dependencies
- **Werkzeug**: WSGI utilities including ProxyFix middleware for deployment
- **Jinja2**: Template engine integrated with Flask for HTML rendering

## Infrastructure Requirements
- **PostgreSQL**: Cloud-hosted database (Neon) with SSL connections
- **Python 3.11**: Runtime environment with modern Python features
- **WSGI Server**: Compatible with standard WSGI deployment (Gunicorn, uWSGI, etc.)
- **Environment Variables**: DATABASE_URL for secure database connection management