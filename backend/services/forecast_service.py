from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from models.transaction import Transaction
from models.budget import Budget
from typing import List, Dict, Optional
from datetime import datetime, date, timedelta
from statistics import mean, linear_regression
import math

class ForecastService:
    def __init__(self, db: Session):
        self.db = db

    def forecast_monthly_expenses(self, user_id: int, months_ahead: int = 3) -> List[Dict]:
        """Forecast expenses for upcoming months based on historical data"""
        # Get historical data (last 6 months)
        current_date = datetime.now().date()
        historical_months = 6

        monthly_expenses = []
        for i in range(historical_months, 0, -1):
            target_date = current_date - timedelta(days=i*30)
            year, month = target_date.year, target_date.month

            expenses = self.db.query(func.sum(Transaction.amount)).filter(
                Transaction.user_id == user_id,
                Transaction.type == "expense",
                extract('year', Transaction.date) == year,
                extract('month', Transaction.date) == month
            ).scalar() or 0.0

            monthly_expenses.append(expenses)

        # Simple forecasting using moving average and trend
        forecasts = []
        for i in range(1, months_ahead + 1):
            forecast_date = current_date + timedelta(days=i*30)
            forecast = self._calculate_forecast(monthly_expenses, i)
            forecasts.append({
                "month": forecast_date.month,
                "year": forecast_date.year,
                "forecasted_expenses": round(forecast, 2),
                "confidence_level": self._calculate_confidence_level(monthly_expenses)
            })

        return forecasts

    def forecast_category_expenses(self, user_id: int, category: str, months_ahead: int = 3) -> List[Dict]:
        """Forecast expenses for a specific category"""
        current_date = datetime.now().date()
        historical_months = 6

        monthly_expenses = []
        for i in range(historical_months, 0, -1):
            target_date = current_date - timedelta(days=i*30)
            year, month = target_date.year, target_date.month

            expenses = self.db.query(func.sum(Transaction.amount)).filter(
                Transaction.user_id == user_id,
                Transaction.type == "expense",
                Transaction.category == category,
                extract('year', Transaction.date) == year,
                extract('month', Transaction.date) == month
            ).scalar() or 0.0

            monthly_expenses.append(expenses)

        forecasts = []
        for i in range(1, months_ahead + 1):
            forecast_date = current_date + timedelta(days=i*30)
            forecast = self._calculate_forecast(monthly_expenses, i)
            forecasts.append({
                "category": category,
                "month": forecast_date.month,
                "year": forecast_date.year,
                "forecasted_expenses": round(forecast, 2)
            })

        return forecasts

    def forecast_budget_performance(self, user_id: int) -> List[Dict]:
        """Forecast how current budgets will perform for the rest of the month"""
        current_date = datetime.now().date()
        current_year = current_date.year
        current_month = current_date.month

        # Get current budgets
        budgets = self.db.query(Budget).filter(
            Budget.user_id == user_id,
            Budget.month == current_month,
            Budget.year == current_year
        ).all()

        # Calculate days in month and days passed
        days_in_month = (date(current_year, current_month + 1, 1) - date(current_year, current_month, 1)).days
        days_passed = current_date.day
        days_remaining = days_in_month - days_passed

        forecasts = []
        for budget in budgets:
            # Get spending so far this month
            spent_so_far = self.db.query(func.sum(Transaction.amount)).filter(
                Transaction.user_id == user_id,
                Transaction.type == "expense",
                Transaction.category == budget.category,
                extract('year', Transaction.date) == current_year,
                extract('month', Transaction.date) == current_month
            ).scalar() or 0.0

            # Calculate daily spending rate
            daily_rate = spent_so_far / days_passed if days_passed > 0 else 0

            # Forecast end-of-month spending
            forecasted_spending = spent_so_far + (daily_rate * days_remaining)

            forecasts.append({
                "category": budget.category,
                "budget_limit": budget.monthly_limit,
                "spent_so_far": round(spent_so_far, 2),
                "forecasted_total": round(forecasted_spending, 2),
                "remaining_budget": round(budget.monthly_limit - forecasted_spending, 2),
                "will_exceed_budget": forecasted_spending > budget.monthly_limit,
                "days_remaining": days_remaining
            })

        return forecasts

    def predict_savings_goal(self, user_id: int, target_amount: float, months: int) -> Dict:
        """Calculate monthly savings needed to reach a financial goal"""
        # Get current monthly income and expenses
        current_date = datetime.now().date()
        current_year = current_date.year
        current_month = current_date.month

        from services.analytics_service import AnalyticsService
        analytics = AnalyticsService(self.db)
        summary = analytics.get_monthly_summary(user_id, current_year, current_month)

        monthly_income = summary['income']
        monthly_expenses = summary['expenses']
        current_savings = monthly_income - monthly_expenses

        # Calculate required monthly savings
        total_needed = target_amount
        monthly_required = total_needed / months

        return {
            "target_amount": target_amount,
            "timeframe_months": months,
            "monthly_savings_required": round(monthly_required, 2),
            "current_monthly_savings": round(current_savings, 2),
            "additional_savings_needed": round(max(0, monthly_required - current_savings), 2),
            "is_achievable": current_savings >= monthly_required,
            "feasibility_score": round((current_savings / monthly_required) * 100, 1) if monthly_required > 0 else 100
        }

    def _calculate_forecast(self, historical_data: List[float], periods_ahead: int) -> float:
        """Calculate forecast using simple exponential smoothing"""
        if not historical_data:
            return 0.0

        # Simple moving average with trend
        if len(historical_data) >= 3:
            # Calculate trend
            recent_avg = mean(historical_data[-3:])
            older_avg = mean(historical_data[-6:-3]) if len(historical_data) >= 6 else recent_avg

            trend = (recent_avg - older_avg) / 3 if older_avg > 0 else 0

            # Forecast with trend
            forecast = recent_avg + (trend * periods_ahead)
            return max(0, forecast)  # Don't forecast negative values
        else:
            # Simple average if insufficient data
            return mean(historical_data)

    def _calculate_confidence_level(self, historical_data: List[float]) -> str:
        """Calculate confidence level in the forecast"""
        if len(historical_data) < 3:
            return "low"
        elif len(historical_data) < 6:
            return "medium"
        else:
            # Calculate coefficient of variation
            avg = mean(historical_data)
            if avg == 0:
                return "low"

            std = math.sqrt(sum((x - avg) ** 2 for x in historical_data) / len(historical_data))
            cv = std / avg

            if cv < 0.2:
                return "high"
            elif cv < 0.4:
                return "medium"
            else:
                return "low"