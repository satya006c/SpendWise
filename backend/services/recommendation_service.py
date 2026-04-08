from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from models.transaction import Transaction
from models.budget import Budget
from typing import List, Dict, Optional
from datetime import datetime, date, timedelta
from services.analytics_service import AnalyticsService
from services.anomaly_service import AnomalyService
from services.forecast_service import ForecastService

class RecommendationService:
    def __init__(self, db: Session):
        self.db = db
        self.analytics = AnalyticsService(db)
        self.anomalies = AnomalyService(db)
        self.forecast = ForecastService(db)

    def get_personalized_recommendations(self, user_id: int) -> List[Dict]:
        """Generate comprehensive personalized financial recommendations"""
        recommendations = []

        # Get current financial health
        health_score = self.analytics.get_financial_health_score(user_id)

        # Budget recommendations
        budget_recs = self._generate_budget_recommendations(user_id)
        recommendations.extend(budget_recs)

        # Spending pattern recommendations
        spending_recs = self._generate_spending_recommendations(user_id)
        recommendations.extend(spending_recs)

        # Savings recommendations
        savings_recs = self._generate_savings_recommendations(user_id, health_score)
        recommendations.extend(savings_recs)

        # Anomaly-based recommendations
        anomaly_recs = self._generate_anomaly_recommendations(user_id)
        recommendations.extend(anomaly_recs)

        # Sort by priority (high, medium, low)
        priority_order = {"high": 0, "medium": 1, "low": 2}
        recommendations.sort(key=lambda x: priority_order.get(x.get("priority", "low"), 2))

        return recommendations[:10]  # Return top 10 recommendations

    def _generate_budget_recommendations(self, user_id: int) -> List[Dict]:
        """Generate budget-related recommendations"""
        recommendations = []

        # Get current budget performance
        current_date = datetime.now().date()
        budget_performance = self.analytics.get_budget_vs_actual(
            user_id, current_date.year, current_date.month
        )

        for budget in budget_performance:
            if budget['percentage_used'] >= 100:
                recommendations.append({
                    "type": "budget_overrun",
                    "title": f"Budget exceeded for {budget['category']}",
                    "description": f"You've spent {budget['percentage_used']:.1f}% of your {budget['category']} budget. Consider reducing spending in this category.",
                    "action": f"Reduce {budget['category']} spending by ${budget['over_by']:.2f} this month",
                    "priority": "high",
                    "category": "budget",
                    "savings_potential": budget['over_by']
                })
            elif budget['percentage_used'] >= 80:
                recommendations.append({
                    "type": "budget_warning",
                    "title": f"Approaching {budget['category']} budget limit",
                    "description": f"You're at {budget['percentage_used']:.1f}% of your {budget['category']} budget.",
                    "action": f"Monitor {budget['category']} spending closely",
                    "priority": "medium",
                    "category": "budget"
                })

        # Suggest budgets for categories without them
        categories_with_transactions = self._get_categories_with_transactions(user_id)
        categories_with_budgets = self._get_categories_with_budgets(user_id, current_date.year, current_date.month)

        missing_budgets = categories_with_transactions - categories_with_budgets
        for category in missing_budgets:
            avg_spending = self._get_average_monthly_spending(user_id, category)
            if avg_spending > 0:
                recommended_budget = avg_spending * 0.9  # Suggest 10% reduction
                recommendations.append({
                    "type": "create_budget",
                    "title": f"Create budget for {category}",
                    "description": f"You spend an average of ${avg_spending:.2f} on {category} monthly but have no budget set.",
                    "action": f"Set a ${recommended_budget:.2f} monthly budget for {category}",
                    "priority": "medium",
                    "category": "budget",
                    "suggested_amount": recommended_budget
                })

        return recommendations

    def _generate_spending_recommendations(self, user_id: int) -> List[Dict]:
        """Generate spending pattern recommendations"""
        recommendations = []

        # Get top spending categories
        top_categories = self.analytics.get_top_spending_categories(user_id, 3)

        for category_data in top_categories:
            category = category_data['category']
            amount = category_data['amount']

            # Check if this category has high spending relative to income
            health_score = self.analytics.get_financial_health_score(user_id)
            monthly_income = self._get_current_month_income(user_id)

            if monthly_income > 0:
                spending_ratio = (amount / 12) / monthly_income  # Monthly average vs income

                if spending_ratio > 0.3:  # More than 30% of income
                    recommendations.append({
                        "type": "high_spending_category",
                        "title": f"High spending in {category}",
                        "description": f"{category} accounts for {spending_ratio:.1f}% of your annual spending.",
                        "action": f"Review and optimize {category} expenses",
                        "priority": "medium",
                        "category": "spending",
                        "potential_savings": amount * 0.1  # Suggest 10% reduction
                    })

        return recommendations

    def _generate_savings_recommendations(self, user_id: int, health_score: Dict) -> List[Dict]:
        """Generate savings and financial health recommendations"""
        recommendations = []

        savings_rate = health_score.get('savings_rate', 0)

        if savings_rate < 10:  # Less than 10% savings rate
            recommendations.append({
                "type": "increase_savings",
                "title": "Increase your savings rate",
                "description": f"Your current savings rate is {savings_rate:.1f}%. Aim for at least 20% of income.",
                "action": "Set up automatic transfers to savings account",
                "priority": "high",
                "category": "savings",
                "target_savings_rate": 20
            })

        if health_score.get('score', 0) < 60:
            recommendations.append({
                "type": "improve_financial_health",
                "title": "Improve your financial health score",
                "description": f"Your financial health score is {health_score.get('score', 0):.1f}/100. Focus on budgeting and reducing expenses.",
                "action": "Create detailed budgets and track spending regularly",
                "priority": "high",
                "category": "health"
            })

        # Emergency fund recommendation
        monthly_expenses = self._get_average_monthly_expenses(user_id)
        emergency_fund_target = monthly_expenses * 6  # 6 months of expenses

        recommendations.append({
            "type": "build_emergency_fund",
            "title": "Build an emergency fund",
            "description": f"Aim to save ${emergency_fund_target:.2f} (6 months of expenses) for emergencies.",
            "action": "Set aside a portion of income each month for emergencies",
            "priority": "medium",
            "category": "savings",
            "target_amount": emergency_fund_target
        })

        return recommendations

    def _generate_anomaly_recommendations(self, user_id: int) -> List[Dict]:
        """Generate recommendations based on spending anomalies"""
        recommendations = []

        # Check for recent anomalies
        anomalies = self.anomalies.detect_unusual_transactions(user_id, 30)

        for anomaly in anomalies[:3]:  # Top 3 anomalies
            recommendations.append({
                "type": "review_unusual_transaction",
                "title": f"Unusual {anomaly['category']} transaction",
                "description": f"Transaction of ${anomaly['amount']:.2f} is outside your normal spending pattern.",
                "action": f"Review and categorize the ${anomaly['amount']:.2f} {anomaly['category']} transaction",
                "priority": "medium",
                "category": "anomaly",
                "transaction_id": anomaly['transaction_id']
            })

        # Check for spending spikes
        spikes = self.anomalies.detect_spending_spikes(user_id, 7)

        for spike in spikes[:2]:  # Top 2 spikes
            recommendations.append({
                "type": "address_spending_spike",
                "title": f"Sudden increase in {spike['category']} spending",
                "description": f"{spike['category']} spending increased by {spike['increase_percentage']:.1f}% compared to last week.",
                "action": f"Review recent {spike['category']} transactions and adjust budget if needed",
                "priority": "medium",
                "category": "spending"
            })

        return recommendations

    def _get_categories_with_transactions(self, user_id: int) -> set:
        """Get all categories that have transactions"""
        results = self.db.query(Transaction.category).filter(
            Transaction.user_id == user_id,
            Transaction.type == "expense"
        ).distinct().all()
        return {r[0] for r in results}

    def _get_categories_with_budgets(self, user_id: int, year: int, month: int) -> set:
        """Get all categories that have budgets"""
        results = self.db.query(Budget.category).filter(
            Budget.user_id == user_id,
            Budget.year == year,
            Budget.month == month
        ).distinct().all()
        return {r[0] for r in results}

    def _get_average_monthly_spending(self, user_id: int, category: str) -> float:
        """Get average monthly spending for a category over last 3 months"""
        current_date = datetime.now().date()

        total_spending = 0
        months_count = 0

        for i in range(3):
            target_date = current_date - timedelta(days=i*30)
            year, month = target_date.year, target_date.month

            spending = self.db.query(func.sum(Transaction.amount)).filter(
                Transaction.user_id == user_id,
                Transaction.type == "expense",
                Transaction.category == category,
                extract('year', Transaction.date) == year,
                extract('month', Transaction.date) == month
            ).scalar() or 0.0

            total_spending += spending
            months_count += 1

        return total_spending / months_count if months_count > 0 else 0

    def _get_current_month_income(self, user_id: int) -> float:
        """Get current month income"""
        current_date = datetime.now().date()
        return self.db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "income",
            extract('year', Transaction.date) == current_date.year,
            extract('month', Transaction.date) == current_date.month
        ).scalar() or 0.0

    def _get_average_monthly_expenses(self, user_id: int) -> float:
        """Get average monthly expenses over last 3 months"""
        current_date = datetime.now().date()

        total_expenses = 0
        months_count = 0

        for i in range(3):
            target_date = current_date - timedelta(days=i*30)
            year, month = target_date.year, target_date.month

            expenses = self.db.query(func.sum(Transaction.amount)).filter(
                Transaction.user_id == user_id,
                Transaction.type == "expense",
                extract('year', Transaction.date) == year,
                extract('month', Transaction.date) == month
            ).scalar() or 0.0

            total_expenses += expenses
            months_count += 1

        return total_expenses / months_count if months_count > 0 else 0