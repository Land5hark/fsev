from flask import render_template, request, flash, redirect, url_for
from app import app
import logging
from lottery_data import get_fresh_data
from optimizer import best_combo, calculate_actual_probability

@app.route('/')
def index():
    """Main page with budget input form"""
    return render_template('index.html')

@app.route('/optimize', methods=['POST'])
def optimize():
    """Process budget and show optimized recommendations"""
    try:
        # Get budget from form
        budget_str = request.form.get('budget', '').strip()
        
        if not budget_str:
            flash('Please enter a budget amount.', 'danger')
            return redirect(url_for('index'))
        
        try:
            budget = float(budget_str)
        except ValueError:
            flash('Please enter a valid number for the budget.', 'danger')
            return redirect(url_for('index'))
        
        if budget <= 0:
            flash('Budget must be greater than $0.', 'danger')
            return redirect(url_for('index'))
        
        if budget > 10000:
            flash('Budget must be less than $10,000 for practical calculations.', 'danger')
            return redirect(url_for('index'))
        
        # Get fresh lottery data
        try:
            df = get_fresh_data()
        except Exception as e:
            logging.error(f"Failed to get lottery data: {e}")
            flash('Unable to fetch current lottery data. Please try again later.', 'danger')
            return redirect(url_for('index'))
        
        if df.empty:
            flash('No lottery games available at this time.', 'warning')
            return redirect(url_for('index'))
        
        # Find optimal combination
        recommendations, total_prob = best_combo(df, budget)
        
        if not recommendations:
            flash(f'No suitable lottery tickets found for budget of ${budget:.2f}. Try increasing your budget.', 'warning')
            return redirect(url_for('index'))
        
        # Calculate actual combined probability
        actual_prob = calculate_actual_probability(recommendations, df)
        
        # Calculate total cost
        total_cost = sum(count * price for count, name, price in recommendations)
        
        # Get detailed game information for display
        detailed_games = []
        for count, name, price in recommendations:
            game_data = df[df['name'] == name].iloc[0]
            detailed_games.append({
                'count': count,
                'name': name,
                'price': price,
                'total_cost': count * price,
                'individual_prob': game_data['top_hit_prob'],
                'top_prizes_remaining': int(game_data['topPrizesRemaining']),
                'total_tickets_remaining': int(game_data['totalTicketsRemaining']),
                'remaining_ratio': game_data['remaining_ratio']
            })
        
        # Sort by total cost descending for better display
        detailed_games.sort(key=lambda x: x['total_cost'], reverse=True)
        
        return render_template('results.html',
                             budget=budget,
                             recommendations=detailed_games,
                             total_cost=total_cost,
                             total_prob=actual_prob,
                             savings=budget - total_cost)
    
    except Exception as e:
        logging.error(f"Error in optimize route: {e}")
        flash('An unexpected error occurred. Please try again.', 'danger')
        return redirect(url_for('index'))

@app.route('/refresh-data')
def refresh_data():
    """Manually refresh lottery data"""
    try:
        df = get_fresh_data()
        flash(f'Successfully refreshed data for {len(df)} lottery games.', 'success')
    except Exception as e:
        logging.error(f"Error refreshing data: {e}")
        flash('Failed to refresh lottery data. Please try again later.', 'danger')
    
    return redirect(url_for('index'))

@app.errorhandler(404)
def not_found_error(error):
    return render_template('index.html'), 404

@app.errorhandler(500)
def internal_error(error):
    flash('An internal error occurred. Please try again.', 'danger')
    return render_template('index.html'), 500
