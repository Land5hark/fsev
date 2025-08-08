# Florida Scratch EV - Lottery Optimization Tool

A web application that provides mathematically optimized Florida scratch-off lottery ticket recommendations based on your budget. This tool helps maximize your chances of winning top prizes by analyzing real-time lottery data and using optimization algorithms.

## Features

- **Real-time Data**: Fetches current scratch-off game data from the Florida Lottery API
- **Mathematical Optimization**: Uses dynamic programming (knapsack algorithm) to find the best ticket combinations
- **Budget-based Recommendations**: Input your budget and get optimized ticket purchase suggestions
- **Probability Calculations**: Calculates win probabilities based on remaining prizes and tickets
- **Responsive Design**: Modern, mobile-friendly interface with dark theme
- **Data Caching**: Intelligent caching system for reliability when API is unavailable

## How It Works

1. **Data Collection**: Automatically fetches current scratch-off game information from Florida Lottery
2. **Probability Analysis**: Calculates top prize hit probability for each game based on:
   - Remaining top prizes
   - Total tickets remaining
   - Original ticket count
3. **Optimization**: Uses knapsack algorithm to maximize expected value within your budget
4. **Recommendations**: Displays optimized ticket combinations with expected probabilities

## Technology Stack

- **Backend**: Python Flask with SQLAlchemy ORM
- **Database**: PostgreSQL for data persistence and caching
- **Frontend**: Bootstrap with custom CSS styling
- **Data Processing**: Pandas for efficient data manipulation
- **Optimization**: Custom dynamic programming implementation

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/florida-scratch-ev.git
cd florida-scratch-ev
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
export DATABASE_URL="your_postgresql_url"
export SESSION_SECRET="your_secret_key"
```

4. Run the application:
```bash
python main.py
```

The application will be available at `http://localhost:5000`

## Usage

1. Visit the homepage
2. Enter your budget (minimum $1, maximum $10,000)
3. Click "Get Recommendations"
4. View your optimized ticket purchase recommendations
5. See the expected probability of winning top prizes

## Database Schema

- **ScratchOffData**: Stores processed lottery game information
- **DataCache**: Caches raw API responses for reliability

## API Data Source

This application uses the official Florida Lottery API:
- Endpoint: `https://floridalottery.com/api/rest/scratch-off?topRemaining=true`
- Provides real-time information about scratch-off games and remaining prizes

## Contributing

Feel free to submit issues and enhancement requests!

## Disclaimer

This tool is for educational and entertainment purposes only. Gambling involves risk, and past performance does not guarantee future results. Please gamble responsibly.

## License

MIT License - see LICENSE file for details