import re
from datetime import datetime, date
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from models.transaction import Transaction
from models.bill import Bill

CATEGORY_KEYWORDS = {
    "groceries": ["grocery", "supermarket", "walmart", "aldi", "kroger", "whole foods", "mart"],
    "rent": ["rent", "lease", "apartment"],
    "utilities": ["electricity", "water", "gas bill", "utility", "internet", "electric", "phone"],
    "transportation": ["uber", "lyft", "taxi", "metro", "bus", "train", "fuel", "gas station"],
    "dining": ["restaurant", "cafe", "coffee", "starbucks", "dine", "dining"],
    "entertainment": ["movie", "netflix", "spotify", "amazon prime", "concert", "ticket"],
    "salary": ["salary", "payroll", "paycheck", "credited", "deposit"],
    "health": ["pharmacy", "doctor", "hospital", "clinic", "insurance"],
    "shopping": ["amazon", "target", "mall", "store", "purchase", "shopping"],
}

BILL_KEYWORDS = ["bill", "due", "payment due", "invoice", "statement"]

AMOUNT_PATTERN = re.compile(r"(\d+[.,]?\d*)")
DATE_PATTERNS = [
    "%Y-%m-%d",
    "%d-%m-%Y",
    "%m/%d/%Y",
    "%d/%m/%Y",
    "%b %d, %Y",
    "%B %d, %Y",
    "%b %d",
    "%B %d",
]

class BankService:
    def __init__(self, db: Session):
        self.db = db

    def import_messages(self, user_id: int, messages: List[str]) -> Dict[str, List[Dict]]:
        created_transactions = []
        updated_bills = []

        for message in messages:
            parsed = self._parse_message(user_id, message)
            if not parsed:
                continue

            transaction_data = parsed.get("transaction")
            bill_data = parsed.get("bill")

            if transaction_data:
                tx = self._create_transaction(user_id, transaction_data)
                created_transactions.append({
                    "id": tx.id,
                    "amount": tx.amount,
                    "type": tx.type,
                    "category": tx.category,
                    "description": tx.description,
                    "payment_method": tx.payment_method,
                    "date": tx.date.isoformat(),
                })

            if bill_data:
                bill = self._create_or_update_bill(user_id, bill_data)
                updated_bills.append({
                    "id": bill.id,
                    "name": bill.name,
                    "amount": bill.amount,
                    "category": bill.category,
                    "due_date": bill.due_date.isoformat() if bill.due_date else None,
                    "next_due_date": bill.next_due_date.isoformat() if bill.next_due_date else None,
                    "last_paid_date": bill.last_paid_date.isoformat() if bill.last_paid_date else None,
                    "status": bill.status,
                    "description": bill.description,
                })

        self.db.commit()
        return {"transactions": created_transactions, "bills": updated_bills}

    def _parse_message(self, user_id: int, message: str) -> Optional[Dict]:
        normalized = message.lower()
        amount = self._extract_amount(normalized)
        if amount is None:
            return None

        date_value = self._extract_date(normalized) or datetime.now().date()
        transaction_type = self._detect_transaction_type(normalized)
        category = self._infer_category(normalized, transaction_type)
        description = message.strip()
        payment_method = self._infer_payment_method(normalized)

        bill = None
        if self._is_bill_message(normalized):
            bill = self._parse_bill_details(normalized, amount, category, date_value, description)

        transaction = {
            "amount": amount,
            "type": transaction_type,
            "category": category,
            "description": description,
            "payment_method": payment_method,
            "date": date_value,
        }

        parsed = {"transaction": transaction}
        if bill:
            parsed["bill"] = bill

        return parsed

    def _create_transaction(self, user_id: int, transaction_data: Dict) -> Transaction:
        new_transaction = Transaction(
            user_id=user_id,
            amount=transaction_data["amount"],
            type=transaction_data["type"],
            category=transaction_data["category"],
            description=transaction_data["description"],
            payment_method=transaction_data["payment_method"],
            date=transaction_data["date"],
        )
        self.db.add(new_transaction)
        self.db.flush()
        return new_transaction

    def _create_or_update_bill(self, user_id: int, bill_data: Dict) -> Bill:
        existing = self.db.query(Bill).filter(
            Bill.user_id == user_id,
            Bill.name == bill_data["name"]
        ).first()

        if existing:
            existing.amount = bill_data["amount"]
            existing.category = bill_data.get("category") or existing.category
            existing.due_date = bill_data.get("due_date") or existing.due_date
            existing.last_paid_date = bill_data.get("last_paid_date") or existing.last_paid_date
            existing.next_due_date = bill_data.get("next_due_date") or existing.next_due_date
            existing.status = bill_data.get("status", existing.status)
            existing.description = bill_data.get("description") or existing.description
            return existing

        bill = Bill(
            user_id=user_id,
            name=bill_data["name"],
            amount=bill_data["amount"],
            category=bill_data.get("category"),
            due_date=bill_data.get("due_date"),
            last_paid_date=bill_data.get("last_paid_date"),
            next_due_date=bill_data.get("next_due_date"),
            status=bill_data.get("status", "pending"),
            description=bill_data.get("description"),
        )
        self.db.add(bill)
        self.db.flush()
        return bill

    def _extract_amount(self, text: str) -> Optional[float]:
        matches = re.findall(r"\$?([0-9]+(?:\.[0-9]{1,2})?)", text)
        if not matches:
            return None
        for match in reversed(matches):
            try:
                amount = float(match.replace(",", ""))
                if amount > 0:
                    return amount
            except ValueError:
                continue
        return None

    def _extract_date(self, text: str) -> Optional[date]:
        for pattern in DATE_PATTERNS:
            try:
                parsed = datetime.strptime(text, pattern)
                if parsed.year < 1900:
                    parsed = parsed.replace(year=datetime.now().year)
                return parsed.date()
            except ValueError:
                continue

        iso_match = re.search(r"(\d{4}-\d{2}-\d{2})", text)
        if iso_match:
            return datetime.strptime(iso_match.group(1), "%Y-%m-%d").date()
        return None

    def _detect_transaction_type(self, text: str) -> str:
        if any(word in text for word in ["credited", "deposit", "salary", "refund", "received"]):
            return "income"
        return "expense"

    def _infer_category(self, text: str, transaction_type: str) -> str:
        if transaction_type == "income":
            return "salary"

        for category, keywords in CATEGORY_KEYWORDS.items():
            if any(keyword in text for keyword in keywords):
                return category
        return "other"

    def _infer_payment_method(self, text: str) -> Optional[str]:
        if "upi" in text or "gpay" in text or "phonepe" in text:
            return "UPI"
        if "visa" in text:
            return "Visa"
        if "mastercard" in text or "master card" in text:
            return "MasterCard"
        if "debit" in text:
            return "Debit Card"
        if "credit" in text:
            return "Credit Card"
        return None

    def _is_bill_message(self, text: str) -> bool:
        return any(keyword in text for keyword in BILL_KEYWORDS)

    def _parse_bill_details(self, text: str, amount: float, category: str, parsed_date: date, description: str) -> Dict:
        name = "Bill"
        due_date = parsed_date
        bill_status = "pending"
        last_paid_date = None
        next_due_date = None

        if "due" in text and "paid" not in text:
            bill_status = "pending"

        if "paid" in text or "debited" in text and "bill" in text:
            bill_status = "paid"
            last_paid_date = parsed_date
            due_date = parsed_date
            next_due_date = None

        for category_name, keywords in CATEGORY_KEYWORDS.items():
            if any(keyword in text for keyword in keywords):
                name = category_name.title() + " Bill"
                break

        due_match = re.search(r"due on ([a-zA-Z0-9,\-/ ]+)", text)
        if due_match:
            parsed_due = self._extract_date(due_match.group(1))
            if parsed_due:
                due_date = parsed_due
                next_due_date = parsed_due

        return {
            "name": name,
            "amount": amount,
            "category": category,
            "due_date": due_date,
            "next_due_date": next_due_date,
            "last_paid_date": last_paid_date,
            "status": bill_status,
            "description": description,
        }