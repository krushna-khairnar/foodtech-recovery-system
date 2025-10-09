#!/usr/bin/env python3

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
from src.ml.churn_prediction import ChurnPredictor
from src.ml.clv_prediction import CLVPredictor
from src.ml.restaurant_scoring import RestaurantScorer

def main():
    print("=" * 60)
    print("TRAINING ML MODELS")
    print("=" * 60)
    
    print("\nLoading data...")
    orders_df = pd.read_csv('data/raw/orders.csv')
    users_df = pd.read_csv('data/raw/users.csv')
    restaurants_df = pd.read_csv('data/raw/restaurants.csv')
    reviews_df = pd.read_csv('data/raw/reviews.csv')
    
    print("\n[1/3] Training Churn Prediction Model...")
    churn_predictor = ChurnPredictor()
    churn_features = churn_predictor.prepare_features(orders_df, users_df)
    churn_predictor.train(churn_features)
    churn_predictor.save_model('models/churn_model.pkl')
    
    predictions = churn_predictor.predict(churn_features)
    predictions[['user_id', 'churn_probability', 'risk_level']].to_csv(
        'data/processed/churn_predictions.csv', index=False
    )
    print("✓ Churn predictions saved to data/processed/churn_predictions.csv")
    
    print("\n[2/3] Training CLV Prediction Model...")
    clv_predictor = CLVPredictor()
    clv_features = clv_predictor.prepare_features(orders_df, users_df)
    clv_predictor.train(clv_features)
    clv_predictor.save_model('models/clv_model.pkl')
    
    clv_predictions = clv_predictor.predict(clv_features)
    clv_predictions[['user_id', 'predicted_clv', 'value_segment']].to_csv(
        'data/processed/clv_predictions.csv', index=False
    )
    print("✓ CLV predictions saved to data/processed/clv_predictions.csv")
    
    print("\n[3/3] Calculating Restaurant Scores...")
    restaurant_scorer = RestaurantScorer()
    restaurant_scores = restaurant_scorer.calculate_scores(
        restaurants_df, orders_df, reviews_df
    )
    restaurant_scores.to_csv('data/processed/restaurant_scores.csv', index=False)
    print("✓ Restaurant scores saved to data/processed/restaurant_scores.csv")
    
    print("\n" + "=" * 60)
    print("ML MODELS TRAINING COMPLETE!")
    print("=" * 60)
    print(f"\nHigh-risk churn customers: {len(predictions[predictions['risk_level'] == 'High']):,}")
    print(f"High-value customers: {len(clv_predictions[clv_predictions['value_segment'] == 'Very High']):,}")
    print(f"Star performer restaurants: {len(restaurant_scores[restaurant_scores['tier'] == 'Star Performer']):,}")

if __name__ == "__main__":
    os.makedirs('models', exist_ok=True)
    os.makedirs('data/processed', exist_ok=True)
    main()