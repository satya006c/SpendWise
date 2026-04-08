from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from models.transaction import Transaction
from models.budget import Budget
from typing import Dict, List, Optional
from datetime import datetime, date
from collections import defaultdict

class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    def get_monthly_summary(self, user_id: int, year: int, month: int) -> Dict:
        """Get income, expense, and balance for a specific month"""
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)

        # Calculate total income
        income = self.db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "income",
            Transaction.date >= start_date,
            Transaction.date < end_date
        ).scalar() or 0.0

        # Calculate total expenses
        expenses = self.db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "expense",
            Transaction.date >= start_date,
            Transaction.date < end_date
        ).scalar() or 0.0

        balance = income - expenses

        return {
            "income": round(income, 2),
            "expenses": round(expenses, 2),
            "balance": round(balance, 2),
            "month": month,
            "year": year
        }

    def get_category_spending(self, user_id: int, year: int, month: int) -> Dict[str, float]:
        """Get spending breakdown by category for a specific month"""
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)

        results = self.db.query(
            Transaction.category,
            func.sum(Transaction.amount)
        ).filter(
            Transaction.user_id == user_id,
            Transaction.type == "expense",
            Transaction.date >= start_date,
            Transaction.date < end_date
        ).group_by(Transaction.category).all()

        return {category: round(amount, 2) for category, amount in results}

    def get_yearly_trends(self, user_id: int, year: int) -> List[Dict]:
        """Get monthly trends for the entire year"""
        trends = []
        for month in range(1, 13):
            summary = self.get_monthly_summary(user_id, year, month)
            trends.append(summary)
        return trends

    def get_top_spending_categories(self, user_id: int, limit: int = 5) -> List[Dict]:
        """Get top spending categories for the current year"""
        current_year = datetime.now().year

        results = self.db.query(
            Transaction.category,
            func.sum(Transaction.amount).label('total')
        ).filter(
            Transaction.user_id == user_id,
            Transaction.type == "expense",
            extract('year', Transaction.date) == current_year
        ).group_by(Transaction.category).order_by(func.sum(Transaction.amount).desc()).limit(limit).all()

        return [{"category": category, "amount": round(total, 2)} for category, total in results]

    def get_budget_vs_actual(self, user_id: int, year: int, month: int) -> List[Dict]:
        """Compare budget limits with actual spending"""
        # Get budgets for the month
        budgets = self.db.query(Budget).filter(
            Budget.user_id == user_id,
            Budget.month == month,
            Budget.year == year
        ).all()

        # Get actual spending
        spending = self.get_category_spending(user_id, year, month)

        result = []
        for budget in budgets:
            actual = spending.get(budget.category, 0.0)
            result.append({
                "category": budget.category,
                "budget_limit": budget.monthly_limit,
                "actual_spending": actual,
                "remaining": budget.monthly_limit - actual,
                "percentage_used": round((actual / budget.monthly_limit) * 100, 2) if budget.monthly_limit > 0 else 0
            })

        return result

    def get_financial_health_score(self, user_id: int) -> Dict:
        """Calculate a basic financial health score (0-100)"""
        current_year = datetime.now().year
        current_month = datetime.now().month

        # Get current month summary
        summary = self.get_monthly_summary(user_id, current_year, current_month)

        # Get budget performance
        budget_performance = self.get_budget_vs_actual(user_id, current_year, current_month)

        # Calculate metrics
        savings_rate = (summary['income'] - summary['expenses']) / summary['income'] * 100 if summary['income'] > 0 else 0

        # Budget adherence (percentage of budgets not exceeded)
        budgets_not_exceeded = sum(1 for b in budget_performance if b['actual_spending'] <= b['budget_limit'])
        budget_adherence = (budgets_not_exceeded / len(budget_performance)) * 100 if budget_performance else 100

        # Simple scoring algorithm
        score = min(100, (savings_rate * 0.6) + (budget_adherence * 0.4))

        return {
            "score": round(score, 1),
            "savings_rate": round(savings_rate, 1),
            "budget_adherence": round(budget_adherence, 1),
            "grade": self._get_grade_from_score(score)
        }

    def _get_grade_from_score(self, score: float) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 70:
            return "C"
        elif score >= 60:
            return "D"
        else:
            return "F"