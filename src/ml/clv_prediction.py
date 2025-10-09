import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import joblib

class CLVPredictor:
    def __init__(self):
        self.model = None
        self.feature_names = None
    
    def prepare_features(self, orders_df, users_df):
        """Prepare features for CLV prediction"""
        
        completed_orders = orders_df[orders_df['status'] == 'completed'].copy()
        completed_orders['order_date'] = pd.to_datetime(completed_orders['order_date'])
        
        user_features = []
        
        for user_id in users_df['user_id'].unique():
            user_orders = completed_orders[completed_orders['user_id'] == user_id]
            
            if len(user_orders) < 2:
                continue
            
            total_spend = user_orders['order_value'].sum()
            avg_order_value = user_orders['order_value'].mean()
            order_frequency = len(user_orders)
            
            first_order = user_orders['order_date'].min()
            last_order = user_orders['order_date'].max()
            customer_age_days = (last_order - first_order).days
            
            if customer_age_days > 0:
                orders_per_day = order_frequency / customer_age_days
            else:
                orders_per_day = order_frequency
            
            order_values = user_orders.sort_values('order_date')['order_value'].values
            if len(order_values) > 1:
                spend_trend = (order_values[-3:].mean() - order_values[:3].mean()) / order_values[:3].mean() if len(order_values) >= 6 else 0
            else:
                spend_trend = 0
            
            recent_orders = len(user_orders[user_orders['order_date'] >= user_orders['order_date'].max() - pd.Timedelta(days=60)])
            
            predicted_clv = total_spend * 1.5
            
            features = {
                'user_id': user_id,
                'total_spend': total_spend,
                'avg_order_value': avg_order_value,
                'order_frequency': order_frequency,
                'customer_age_days': customer_age_days,
                'orders_per_day': orders_per_day,
                'spend_trend': spend_trend,
                'recent_orders': recent_orders,
                'clv': predicted_clv
            }
            
            user_features.append(features)
        
        features_df = pd.DataFrame(user_features)
        return features_df
    
    def train(self, features_df, test_size=0.2):
        """Train CLV prediction model"""
        
        X = features_df.drop(['user_id', 'clv'], axis=1)
        y = features_df['clv']
        
        self.feature_names = X.columns.tolist()
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=15,
            min_samples_split=10,
            random_state=42,
            n_jobs=-1
        )
        
        self.model.fit(X_train, y_train)
        
        y_pred = self.model.predict(X_test)
        
        print("\nCLV Prediction Model Performance:")
        print(f"Mean Absolute Error: ₹{mean_absolute_error(y_test, y_pred):.2f}")
        print(f"R² Score: {r2_score(y_test, y_pred):.3f}")
        
        feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print("\nFeature Importance:")
        print(feature_importance)
        
        return self.model
    
    def predict(self, features_df):
        """Predict CLV for users"""
        
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        X = features_df[self.feature_names]
        
        clv_predicted = self.model.predict(X)
        
        features_df['predicted_clv'] = clv_predicted
        features_df['value_segment'] = pd.qcut(
            features_df['predicted_clv'],
            q=4,
            labels=['Low', 'Medium', 'High', 'Very High'],
            duplicates='drop'
        )
        
        return features_df
    
    def save_model(self, filepath='models/clv_model.pkl'):
        """Save trained model"""
        import os
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'feature_names': self.feature_names
        }, filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath='models/clv_model.pkl'):
        """Load trained model"""
        data = joblib.load(filepath)
        self.model = data['model']
        self.feature_names = data['feature_names']
        print(f"Model loaded from {filepath}")