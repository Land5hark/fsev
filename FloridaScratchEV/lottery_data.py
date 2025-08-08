import requests
import pandas as pd
import logging
import os
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import re
from app import db
from models import ScratchOffData, DataCache

# RapidAPI endpoint for Florida Lottery data
RAPIDAPI_URL = "https://florida-lottery-scratch-off-tickets-data.p.rapidapi.com/all"
# Florida Lottery API endpoint (backup)
TOP_URL = "https://floridalottery.com/api/rest/scratch-off?topRemaining=true"

def scrape_florida_lottery_data():
    """Scrape real lottery data from Florida Lottery website"""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        response = requests.get("https://floridalottery.com/games/scratch-offs/top-remaining-prizes", headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find the table with lottery data
        games_data = []
        table = soup.find('table')
        if table:
            rows = table.find_all('tr')[1:]  # Skip header row
            
            for row in rows:
                cells = row.find_all('td')
                if len(cells) >= 4:
                    # Extract game name and ID
                    game_link = cells[0].find('a')
                    if game_link:
                        game_text = game_link.get_text(strip=True)
                        # Extract game ID from the text (e.g., "JAWS(#7029)" -> "7029")
                        game_id_match = re.search(r'#(\d+)', game_text)
                        game_id = game_id_match.group(1) if game_id_match else "0"
                        # Extract game name (everything before the (#ID))
                        game_name = re.sub(r'\(#\d+\)', '', game_text).strip()
                    else:
                        continue
                    
                    # Extract top prize
                    top_prize_text = cells[1].get_text(strip=True)
                    
                    # Extract remaining prizes (e.g., "2 of 8" -> remaining=2, start=8)
                    remaining_text = cells[2].get_text(strip=True)
                    remaining_match = re.search(r'(\d+) of (\d+)', remaining_text)
                    if remaining_match:
                        prizes_remaining = int(remaining_match.group(1))
                        prizes_start = int(remaining_match.group(2))
                    else:
                        continue
                    
                    # Extract ticket price
                    price_text = cells[3].get_text(strip=True)
                    price_match = re.search(r'\$(\d+)', price_text)
                    if price_match:
                        price = int(price_match.group(1))
                    else:
                        continue
                    
                    # Estimate total tickets (using reasonable multipliers based on prize tiers)
                    if price == 1:
                        ticket_multiplier = 500000
                    elif price == 2:
                        ticket_multiplier = 400000
                    elif price == 5:
                        ticket_multiplier = 300000
                    elif price == 10:
                        ticket_multiplier = 200000
                    elif price == 20:
                        ticket_multiplier = 150000
                    elif price == 30:
                        ticket_multiplier = 100000
                    elif price == 50:
                        ticket_multiplier = 50000
                    else:
                        ticket_multiplier = 250000
                    
                    total_tickets_start = prizes_start * ticket_multiplier
                    # Assume tickets remaining proportional to top prizes remaining
                    remaining_ratio = prizes_remaining / prizes_start if prizes_start > 0 else 0
                    total_tickets_remaining = int(total_tickets_start * max(remaining_ratio, 0.1))  # At least 10% remaining
                    
                    games_data.append({
                        "gameId": game_id,
                        "name": game_name,
                        "price": price,
                        "topPrizesStart": prizes_start,
                        "topPrizesRemaining": prizes_remaining,
                        "totalTicketsStart": total_tickets_start,
                        "totalTicketsRemaining": total_tickets_remaining
                    })
        
        logging.info(f"Successfully scraped {len(games_data)} real Florida Lottery games")
        return games_data
        
    except Exception as e:
        logging.error(f"Error scraping Florida Lottery data: {e}")
        raise e

def fetch_rapidapi_data():
    """Fetch lottery data from RapidAPI service"""
    try:
        api_key = os.getenv("RAPIDAPI_KEY")
        if not api_key:
            raise ValueError("RAPIDAPI_KEY not found in environment variables")
        
        headers = {
            "X-RapidAPI-Key": api_key,
            "X-RapidAPI-Host": "florida-lottery-scratch-off-tickets-data.p.rapidapi.com"
        }
        
        response = requests.get(RAPIDAPI_URL, headers=headers, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        logging.info(f"Successfully fetched {len(data)} lottery games from RapidAPI")
        return data
        
    except Exception as e:
        logging.error(f"Error fetching from RapidAPI: {e}")
        raise e

def fetch_json():
    """Fetch lottery data from multiple sources with fallbacks"""
    data = None
    
    # Try RapidAPI first if key is available
    try:
        if os.getenv("RAPIDAPI_KEY"):
            data = fetch_rapidapi_data()
            
            # Cache the data
            cache_entry = DataCache.query.first()
            if cache_entry:
                cache_entry.set_data(data)
                cache_entry.timestamp = datetime.utcnow()
            else:
                cache_entry = DataCache()
                cache_entry.set_data(data)
                db.session.add(cache_entry)
            
            db.session.commit()
            logging.info(f"Successfully fetched and cached {len(data)} lottery games from RapidAPI")
            return data
            
    except Exception as e:
        logging.error(f"RapidAPI failed: {e}")
        data = None
    
    # Try web scraping as primary fallback
    if data is None:
        try:
            data = scrape_florida_lottery_data()
            
            # Cache the scraped data
            cache_entry = DataCache.query.first()
            if cache_entry:
                cache_entry.set_data(data)
                cache_entry.timestamp = datetime.utcnow()
            else:
                cache_entry = DataCache()
                cache_entry.set_data(data)
                db.session.add(cache_entry)
            
            db.session.commit()
            logging.info(f"Successfully fetched and cached {len(data)} lottery games from web scraping")
            return data
            
        except Exception as e:
            logging.error(f"Web scraping failed: {e}")
            data = None
    
    # Try original API as additional fallback
    if data is None:
        try:
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            response = requests.get(TOP_URL, headers=headers, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            # Cache the raw data
            cache_entry = DataCache.query.first()
            if cache_entry:
                cache_entry.set_data(data)
                cache_entry.timestamp = datetime.utcnow()
            else:
                cache_entry = DataCache()
                cache_entry.set_data(data)
                db.session.add(cache_entry)
            
            db.session.commit()
            logging.info(f"Successfully fetched and cached {len(data)} lottery games from original API")
            return data
            
        except requests.RequestException as e:
            logging.error(f"Original API also failed: {e}")
            data = None
    
    # Use cached data as last resort
    if data is None:
        cache_entry = DataCache.query.first()
        if cache_entry:
            logging.info("Using cached lottery data as fallback")
            return cache_entry.get_data()
        else:
            raise Exception("All data sources failed and no cache available.")

def normalize_data(data):
    """Normalize lottery data and calculate probabilities"""
    try:
        # Use pandas to normalize the JSON data
        df = pd.json_normalize(data)
        
        # Keep only the required columns
        required_columns = [
            'gameId', 'name', 'price', 'topPrizesStart', 
            'topPrizesRemaining', 'totalTicketsStart', 'totalTicketsRemaining'
        ]
        
        # Check if columns exist and filter
        available_columns = [col for col in required_columns if col in df.columns]
        if not available_columns:
            raise ValueError("No required columns found in lottery data")
        
        df = df[available_columns]
        
        # Convert numeric columns
        numeric_columns = ['price', 'topPrizesStart', 'topPrizesRemaining', 
                          'totalTicketsStart', 'totalTicketsRemaining']
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Remove rows with missing or invalid data
        df = df.dropna()
        df = df[df['topPrizesStart'] > 0]
        df = df[df['totalTicketsStart'] > 0]
        df = df[df['topPrizesRemaining'] >= 0]
        df = df[df['totalTicketsRemaining'] > 0]
        
        # Calculate probabilities
        df['remaining_ratio'] = df['topPrizesRemaining'] / df['topPrizesStart']
        
        # Calculate top hit probability (remaining top prizes / remaining tickets)
        # Adjusted for the proportion of tickets still available
        ticket_ratio = df['totalTicketsRemaining'] / df['totalTicketsStart']
        df['top_hit_prob'] = df['remaining_ratio'] / ticket_ratio
        
        # Handle infinite or NaN values
        df.loc[:, 'top_hit_prob'] = df['top_hit_prob'].replace([float('inf'), -float('inf')], 0)
        df.loc[:, 'top_hit_prob'] = df['top_hit_prob'].fillna(0)
        
        logging.info(f"Normalized {len(df)} valid lottery games")
        return df
    
    except Exception as e:
        logging.error(f"Error normalizing lottery data: {e}")
        raise e

def update_database(df):
    """Update the database with normalized lottery data"""
    try:
        # Clear existing data
        ScratchOffData.query.delete()
        
        # Insert new data
        for _, row in df.iterrows():
            game = ScratchOffData(
                game_id=str(row['gameId']),
                name=row['name'],
                price=float(row['price']),
                top_prizes_start=int(row['topPrizesStart']),
                top_prizes_remaining=int(row['topPrizesRemaining']),
                total_tickets_start=int(row['totalTicketsStart']),
                total_tickets_remaining=int(row['totalTicketsRemaining']),
                remaining_ratio=float(row['remaining_ratio']),
                top_hit_prob=float(row['top_hit_prob'])
            )
            db.session.add(game)
        
        db.session.commit()
        logging.info(f"Updated database with {len(df)} lottery games")
    
    except Exception as e:
        logging.error(f"Error updating database: {e}")
        db.session.rollback()
        raise e

def get_fresh_data():
    """Get fresh lottery data, either from API or recent cache"""
    try:
        # Check if we have recent data (less than 1 hour old)
        recent_data = ScratchOffData.query.first()
        if recent_data and recent_data.last_updated > datetime.utcnow() - timedelta(hours=1):
            logging.info("Using recent database data")
            games = ScratchOffData.query.all()
            df_data = []
            for game in games:
                df_data.append({
                    'gameId': game.game_id,
                    'name': game.name,
                    'price': game.price,
                    'topPrizesStart': game.top_prizes_start,
                    'topPrizesRemaining': game.top_prizes_remaining,
                    'totalTicketsStart': game.total_tickets_start,
                    'totalTicketsRemaining': game.total_tickets_remaining,
                    'remaining_ratio': game.remaining_ratio,
                    'top_hit_prob': game.top_hit_prob
                })
            return pd.DataFrame(df_data)
        
        # Fetch fresh data
        raw_data = fetch_json()
        df = normalize_data(raw_data)
        update_database(df)
        return df
    
    except Exception as e:
        logging.error(f"Error getting fresh data: {e}")
        # Try to get any available database data as fallback
        games = ScratchOffData.query.all()
        if games:
            logging.info("Using fallback database data")
            df_data = []
            for game in games:
                df_data.append({
                    'gameId': game.game_id,
                    'name': game.name,
                    'price': game.price,
                    'topPrizesStart': game.top_prizes_start,
                    'topPrizesRemaining': game.top_prizes_remaining,
                    'totalTicketsStart': game.total_tickets_start,
                    'totalTicketsRemaining': game.total_tickets_remaining,
                    'remaining_ratio': game.remaining_ratio,
                    'top_hit_prob': game.top_hit_prob
                })
            return pd.DataFrame(df_data)
        raise e
