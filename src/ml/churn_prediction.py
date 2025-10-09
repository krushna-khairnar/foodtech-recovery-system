import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score
import joblib
from datetime import datetime, timedelta

class ChurnPredictor:
    def __init__(self):
        self.model = None
        self.feature_names = None
    
    def prepare_features(self, orders_df, users_df, reference_date=None):
        """Prepare features for churn prediction"""
        
        if reference_date is None:
            reference_date = orders_df['order_date'].max()
        
        if isinstance(reference_date, str):
            reference_date = pd.to_datetime(reference_date)
        
        completed_orders = orders_df[orders_df['status'] == 'completed'].copy()
        completed_orders['order_date'] = pd.to_datetime(completed_orders['order_date'])
        
        user_features = []
        
        for user_id in users_df['user_id'].unique():
            user_orders = completed_orders[completed_orders['user_id'] == user_id]
            
            if len(user_orders) == 0:
                continue
            
            last_order_date = user_orders['order_date'].max()
            recency = (reference_date - last_order_date).days
            
            orders_30d = len(user_orders[user_orders['order_date'] >= reference_date - timedelta(days=30)])
            orders_60d = len(user_orders[user_orders['order_date'] >= reference_date - timedelta(days=60)])
            orders_90d = len(user_orders[user_orders['order_date'] >= reference_date - timedelta(days=90)])
            
            total_orders = len(user_orders)
            avg_order_value = user_orders['order_value'].mean()
            total_spend = user_orders['order_value'].sum()
            
            order_values = user_orders.sort_values('order_date')['order_value'].values
            if len(order_values) > 1:
                aov_trend = (order_values[-1] - order_values[0]) / order_values[0] if order_values[0] > 0 else 0
            else:
                aov_trend = 0
            
            churn_label = 1 if recency > 45 else 0
            
            features = {
                'user_id': user_id,
                'recency': recency,
                'orders_30d': orders_30d,
                'orders_60d': orders_60d,
                'orders_90d': orders_90d,
                'total_orders': total_orders,
                'avg_order_value': avg_order_value,
                'total_spend': total_spend,
                'aov_trend': aov_trend,
                'churn': churn_label
            }
            
            user_features.append(features)
        
        features_df = pd.DataFrame(user_features)
        return features_df
    
    def train(self, features_df, test_size=0.2):
        """Train churn prediction model"""
        
        X = features_df.drop(['user_id', 'churn'], axis=1)
        y = features_df['churn']
        
        self.feature_names = X.columns.tolist()
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=20,
            random_state=42,
            n_jobs=-1
        )
        
        self.model.fit(X_train, y_train)
        
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        print("\nChurn Prediction Model Performance:")
        print(classification_report(y_test, y_pred))
        print(f"ROC AUC Score: {roc_auc_score(y_test, y_pred_proba):.3f}")
        
        feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print("\nFeature Importance:")
        print(feature_importance)
        
        return self.model
    
    def predict(self, features_df):
        """Predict churn probability for users"""
        
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        X = features_df[self.feature_names]
        
        churn_proba = self.model.predict_proba(X)[:, 1]
        
        features_df['churn_probability'] = churn_proba
        features_df['risk_level'] = features_df['churn_probability'].apply(
            lambda x: 'High' if x > 0.7 else ('Medium' if x > 0.4 else 'Low')
        )
        
        return features_df
    
    def save_model(self, filepath='models/churn_model.pkl'):
        """Save trained model"""
        import os
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'feature_names': self.feature_names
        }, filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath='models/churn_model.pkl'):
        """Load trained model"""
        data = joblib.load(filepath)
        self.model = data['model']
        self.feature_names = data['feature_names']
        print(f"Model loaded from {filepath}")