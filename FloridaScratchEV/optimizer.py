import pandas as pd
import logging
from typing import List, Tuple

def knapsack_optimize(items: List[Tuple[float, float, str]], budget: float) -> Tuple[List[Tuple[int, str, float]], float]:
    """
    Solve the knapsack problem to find optimal ticket combinations.
    
    Args:
        items: List of (price, probability, name) tuples
        budget: Maximum budget to spend
    
    Returns:
        Tuple of (recommendations, total probability)
        recommendations: List of (count, name, price) tuples
        total probability: Combined probability of winning top prize
    """
    try:
        if not items or budget <= 0:
            return [], 0.0
        
        # Convert budget to cents to work with integers
        budget_cents = int(budget * 100)
        
        # Convert prices to cents and filter affordable items
        affordable_items = []
        for price, prob, name in items:
            price_cents = int(price * 100)
            if price_cents <= budget_cents:
                affordable_items.append((price_cents, prob, name, price))
        
        if not affordable_items:
            return [], 0.0
        
        n = len(affordable_items)
        
        # Dynamic programming table
        # dp[i][w] = maximum probability with first i items and budget w
        dp = [[0.0 for _ in range(budget_cents + 1)] for _ in range(n + 1)]
        
        # Fill the DP table
        for i in range(1, n + 1):
            price_cents, prob, name, original_price = affordable_items[i - 1]
            
            for w in range(budget_cents + 1):
                # Don't take the item
                dp[i][w] = dp[i - 1][w]
                
                # Take the item if it fits
                if price_cents <= w:
                    # For lottery tickets, probabilities don't simply add
                    # We use the formula: 1 - (1 - p1) * (1 - p2) for independent events
                    # But for simplicity in this optimization, we'll use additive approximation
                    # since individual probabilities are typically small
                    new_prob = dp[i - 1][w - price_cents] + prob
                    if new_prob > dp[i][w]:
                        dp[i][w] = new_prob
        
        # Backtrack to find the solution
        w = budget_cents
        result = {}  # name -> count
        total_prob = dp[n][w]
        
        for i in range(n, 0, -1):
            if dp[i][w] != dp[i - 1][w]:
                price_cents, prob, name, original_price = affordable_items[i - 1]
                result[name] = result.get(name, 0) + 1
                w -= price_cents
        
        # Convert result to the expected format
        recommendations = []
        for name, count in result.items():
            # Find the original price for this item
            original_price = next(price for price, _, item_name, _ in affordable_items if item_name == name)
            recommendations.append((count, name, original_price))
        
        logging.info(f"Knapsack optimization found {len(recommendations)} item types with total probability {total_prob:.6f}")
        return recommendations, total_prob
    
    except Exception as e:
        logging.error(f"Error in knapsack optimization: {e}")
        return [], 0.0

def best_combo(df: pd.DataFrame, budget: float) -> Tuple[List[Tuple[int, str, float]], float]:
    """
    Find the best combination of lottery tickets within budget.
    
    Args:
        df: DataFrame with lottery game data
        budget: Maximum budget to spend
    
    Returns:
        Tuple of (recommendations, total probability)
    """
    try:
        if df.empty or budget <= 0:
            return [], 0.0
        
        # Filter games that are within budget and have positive probability
        affordable_games = df[
            (df['price'] <= budget) & 
            (df['top_hit_prob'] > 0) &
            (df['topPrizesRemaining'] > 0)
        ].copy()
        
        if affordable_games.empty:
            logging.warning(f"No affordable games found for budget ${budget}")
            return [], 0.0
        
        # Sort by probability/price ratio for better optimization
        affordable_games = affordable_games.copy()
        affordable_games['efficiency'] = affordable_games['top_hit_prob'] / affordable_games['price']
        affordable_games = affordable_games.sort_values('efficiency', ascending=False)
        
        # Prepare items for knapsack algorithm
        items = []
        for _, row in affordable_games.iterrows():
            items.append((
                float(row['price']),
                float(row['top_hit_prob']),
                row['name']
            ))
        
        # Run knapsack optimization
        recommendations, total_prob = knapsack_optimize(items, budget)
        
        logging.info(f"Best combo for ${budget}: {len(recommendations)} recommendations, total prob: {total_prob:.6f}")
        return recommendations, total_prob
    
    except Exception as e:
        logging.error(f"Error finding best combo: {e}")
        return [], 0.0

def calculate_actual_probability(recommendations: List[Tuple[int, str, float]], df: pd.DataFrame) -> float:
    """
    Calculate the actual combined probability using proper probability mathematics.
    
    Args:
        recommendations: List of (count, name, price) tuples
        df: DataFrame with lottery game data
    
    Returns:
        Combined probability of winning at least one top prize
    """
    try:
        if not recommendations:
            return 0.0
        
        # Calculate probability of NOT winning any top prize
        prob_no_win = 1.0
        
        for count, name, price in recommendations:
            # Find the game data
            game_data = df[df['name'] == name].iloc[0]
            individual_prob = game_data['top_hit_prob']
            
            # Probability of not winning with this ticket type
            prob_no_win_this_type = (1 - individual_prob) ** count
            prob_no_win *= prob_no_win_this_type
        
        # Probability of winning at least one
        combined_prob = 1 - prob_no_win
        
        return combined_prob
    
    except Exception as e:
        logging.error(f"Error calculating actual probability: {e}")
        return 0.0
