from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from models.transaction import Transaction
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from statistics import mean, stdev
import math

class AnomalyService:
    def __init__(self, db: Session):
        self.db = db

    def detect_unusual_transactions(self, user_id: int, days: int = 30) -> List[Dict]:
        """Detect transactions that are unusual compared to user's spending patterns"""
        # Get transactions from the last N days
        cutoff_date = datetime.now().date() - timedelta(days=days)
        recent_transactions = self.db.query(Transaction).filter(
            Transaction.user_id == user_id,
            Transaction.date >= cutoff_date,
            Transaction.type == "expense"
        ).order_by(Transaction.date.desc()).all()

        if len(recent_transactions) < 10:  # Need minimum data for analysis
            return []

        # Calculate baseline statistics for each category
        category_stats = self._calculate_category_baselines(user_id, days * 2)  # Use longer period for baseline

        anomalies = []
        for transaction in recent_transactions:
            if transaction.category in category_stats:
                stats = category_stats[transaction.category]
                if self._is_anomaly(transaction.amount, stats):
                    anomalies.append({
                        "transaction_id": transaction.id,
                        "amount": transaction.amount,
                        "category": transaction.category,
                        "date": transaction.date.isoformat(),
                        "description": transaction.description,
                        "anomaly_type": self._classify_anomaly(transaction.amount, stats),
                        "expected_range": {
                            "min": round(stats['mean'] - 2 * stats['std'], 2),
                            "max": round(stats['mean'] + 2 * stats['std'], 2)
                        }
                    })

        return anomalies[:10]  # Return top 10 anomalies

    def detect_budget_alerts(self, user_id: int) -> List[Dict]:
        """Check for budget alerts and warnings"""
        from services.analytics_service import AnalyticsService

        current_date = datetime.now().date()
        current_year = current_date.year
        current_month = current_date.month

        analytics = AnalyticsService(self.db)
        budget_performance = analytics.get_budget_vs_actual(user_id, current_year, current_month)

        alerts = []
        for budget in budget_performance:
            if budget['percentage_used'] >= 100:
                alerts.append({
                    "type": "budget_exceeded",
                    "category": budget['category'],
                    "budget_limit": budget['budget_limit'],
                    "actual_spending": budget['actual_spending'],
                    "over_by": round(budget['actual_spending'] - budget['budget_limit'], 2),
                    "severity": "high"
                })
            elif budget['percentage_used'] >= 80:
                alerts.append({
                    "type": "budget_warning",
                    "category": budget['category'],
                    "budget_limit": budget['budget_limit'],
                    "actual_spending": budget['actual_spending'],
                    "remaining": budget['remaining'],
                    "percentage_used": budget['percentage_used'],
                    "severity": "medium"
                })

        return alerts

    def detect_spending_spikes(self, user_id: int, days: int = 7) -> List[Dict]:
        """Detect sudden increases in spending compared to previous periods"""
        current_date = datetime.now().date()
        current_period_end = current_date
        current_period_start = current_date - timedelta(days=days)

        previous_period_end = current_period_start
        previous_period_start = current_period_start - timedelta(days=days)

        # Calculate spending for current and previous periods
        current_spending = self._get_total_spending_by_category(
            user_id, current_period_start, current_period_end
        )
        previous_spending = self._get_total_spending_by_category(
            user_id, previous_period_start, previous_period_end
        )

        spikes = []
        for category, current_amount in current_spending.items():
            previous_amount = previous_spending.get(category, 0)
            if previous_amount > 0:
                increase_percentage = ((current_amount - previous_amount) / previous_amount) * 100
                if increase_percentage >= 50:  # 50% increase threshold
                    spikes.append({
                        "category": category,
                        "current_spending": round(current_amount, 2),
                        "previous_spending": round(previous_amount, 2),
                        "increase_percentage": round(increase_percentage, 1),
                        "period_days": days,
                        "severity": "high" if increase_percentage >= 100 else "medium"
                    })

        return sorted(spikes, key=lambda x: x['increase_percentage'], reverse=True)

    def _calculate_category_baselines(self, user_id: int, days: int) -> Dict[str, Dict]:
        """Calculate mean and standard deviation for each spending category"""
        cutoff_date = datetime.now().date() - timedelta(days=days)

        # Group transactions by category and calculate stats
        category_stats = {}

        categories = self.db.query(Transaction.category).filter(
            Transaction.user_id == user_id,
            Transaction.date >= cutoff_date,
            Transaction.type == "expense"
        ).distinct().all()

        for (category,) in categories:
            amounts = self.db.query(Transaction.amount).filter(
                Transaction.user_id == user_id,
                Transaction.category == category,
                Transaction.date >= cutoff_date,
                Transaction.type == "expense"
            ).all()

            amounts = [a[0] for a in amounts]
            if len(amounts) >= 3:  # Need at least 3 transactions for meaningful stats
                mean_val = mean(amounts)
                std_val = stdev(amounts) if len(amounts) > 1 else 0
                category_stats[category] = {
                    'mean': mean_val,
                    'std': std_val,
                    'count': len(amounts),
                    'min': min(amounts),
                    'max': max(amounts)
                }

        return category_stats

    def _is_anomaly(self, amount: float, stats: Dict) -> bool:
        """Check if an amount is an anomaly based on statistical measures"""
        if stats['std'] == 0:
            # If no variation, consider amounts outside 20% range as anomalies
            return abs(amount - stats['mean']) > (stats['mean'] * 0.2)

        # Use 2 standard deviations as threshold
        threshold = 2 * stats['std']
        return abs(amount - stats['mean']) > threshold

    def _classify_anomaly(self, amount: float, stats: Dict) -> str:
        """Classify the type of anomaly"""
        if amount > stats['mean'] + 2 * stats['std']:
            return "high_amount"
        elif amount < stats['mean'] - 2 * stats['std']:
            return "low_amount"
        else:
            return "unusual_amount"

    def _get_total_spending_by_category(self, user_id: int, start_date: datetime.date, end_date: datetime.date) -> Dict[str, float]:
        """Get total spending by category for a date range"""
        results = self.db.query(
            Transaction.category,
            func.sum(Transaction.amount)
        ).filter(
            Transaction.user_id == user_id,
            Transaction.type == "expense",
            Transaction.date >= start_date,
            Transaction.date <= end_date
        ).group_by(Transaction.category).all()

        return {category: total for category, total in results}