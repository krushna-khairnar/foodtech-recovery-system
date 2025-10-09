import pandas as pd
import numpy as np

class RestaurantScorer:
    def __init__(self):
        self.weights = {
            'revenue': 0.30,
            'order_volume': 0.20,
            'rating': 0.20,
            'fulfillment': 0.15,
            'growth': 0.15
        }
    
    def calculate_scores(self, restaurants_df, orders_df, reviews_df):
        """Calculate performance scores for restaurants"""
        
        completed_orders = orders_df[orders_df['status'] == 'completed'].copy()
        
        restaurant_scores = []
        
        for restaurant_id in restaurants_df['restaurant_id'].unique():
            restaurant = restaurants_df[restaurants_df['restaurant_id'] == restaurant_id].iloc[0]
            rest_orders = completed_orders[completed_orders['restaurant_id'] == restaurant_id]
            rest_reviews = reviews_df[reviews_df['restaurant_id'] == restaurant_id]
            
            if len(rest_orders) == 0:
                continue
            
            total_revenue = rest_orders['order_value'].sum()
            order_volume = len(rest_orders)
            
            if len(rest_reviews) > 0:
                avg_rating = rest_reviews['rating'].mean()
            else:
                avg_rating = restaurant['avg_rating']
            
            total_restaurant_orders = len(orders_df[orders_df['restaurant_id'] == restaurant_id])
            fulfillment_rate = len(rest_orders) / total_restaurant_orders if total_restaurant_orders > 0 else 0
            
            rest_orders['order_date'] = pd.to_datetime(rest_orders['order_date'])
            recent_orders = len(rest_orders[rest_orders['order_date'] >= rest_orders['order_date'].max() - pd.Timedelta(days=30)])
            old_orders = len(rest_orders[rest_orders['order_date'] <= rest_orders['order_date'].min() + pd.Timedelta(days=30)])
            growth_rate = (recent_orders - old_orders) / old_orders if old_orders > 0 else 0
            
            revenue_score = min(np.log1p(total_revenue) / np.log1p(100000) * 100, 100)
            volume_score = min(np.log1p(order_volume) / np.log1p(1000) * 100, 100)
            rating_score = (avg_rating / 5) * 100
            fulfillment_score = fulfillment_rate * 100
            growth_score = min(max(growth_rate * 100, 0), 100)
            
            overall_score = (
                revenue_score * self.weights['revenue'] +
                volume_score * self.weights['order_volume'] +
                rating_score * self.weights['rating'] +
                fulfillment_score * self.weights['fulfillment'] +
                growth_score * self.weights['growth']
            )
            
            if overall_score >= 80:
                tier = 'Star Performer'
            elif overall_score >= 60:
                tier = 'Growth Potential'
            elif overall_score >= 40:
                tier = 'Average'
            else:
                tier = 'At-Risk'
            
            restaurant_scores.append({
                'restaurant_id': restaurant_id,
                'name': restaurant['name'],
                'cuisine_type': restaurant['cuisine_type'],
                'area': restaurant['area'],
                'total_revenue': float(total_revenue),
                'order_volume': order_volume,
                'avg_rating': round(avg_rating, 2),
                'fulfillment_rate': round(fulfillment_rate * 100, 2),
                'growth_rate': round(growth_rate * 100, 2),
                'overall_score': round(overall_score, 2),
                'tier': tier
            })
        
        scores_df = pd.DataFrame(restaurant_scores)
        scores_df = scores_df.sort_values('overall_score', ascending=False)
        
        return scores_df