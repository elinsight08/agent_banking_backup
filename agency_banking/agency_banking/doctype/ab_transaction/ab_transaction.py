# Copyright (c) 2025, tafadzwa barwa and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import re
from typing import Dict, Any, Optional
from frappe import _

class ABTransaction(Document):
    """
    AB Transaction document class for handling various transaction types
    and calculating income based on service-specific formulas.
    """
    # Define allowed variables for formula validation
    ALLOWED_FORMULA_VARIABLES = {
        'cashin_amount', 'cashout_amount', 'swipe_amount',
        'other_amount', 'amount'
    }

    # Define allowed operators and functions for security
    ALLOWED_OPERATORS = {'+', '-', '*', '/', '(', ')', '.', ' '}
    ALLOWED_FUNCTIONS = {'min', 'max', 'abs', 'round'}
    def on_cancel(self):
        print("Pass doc under workflow.........................")

    def before_validate(self):
        print("===before_validate==================")
		# Services that require terminal-based mapping
        terminal_based_services = {
			'ZESA': {'ZB POS': 'ZESA - ZB', 'CBZ POS': 'ZESA - CBZ'},
			'School Fees': {'ZB POS': 'School Fees - ZB', 'CBZ POS': 'School Fees - CBZ'},
			'DSTV': {'ZB POS': 'DSTV - ZB', 'CBZ POS': 'DSTV - CBZ'}
		}
		# Services that map directly without terminal consideration
        direct_services = {
			'Bank Withdrawal': 'Bank Withdrawal',
			'Bank Deposit': 'Bank Deposit'
		}
		# Check terminal-based services first
        if self.hidden_service in terminal_based_services:
            terminal_mapping = terminal_based_services[self.hidden_service]
            self.service = terminal_mapping.get(self.terminal)
		# Then check direct services
        elif self.hidden_service in direct_services:
            if direct_services[self.hidden_service] == "Bank Deposit":
                pass
            elif direct_services[self.hidden_service] == "Bank Withdrawal":
                if self.terminal == "ZB POS":
                    self.service = "ZB Bank"
                    self.transaction_type = ''
                elif self.terminal == "CBZ POS":
                    self.service = "CBZ Bank"
                    self.transaction_type = ''
    def on_update(self):
        direct_services = {
			'Bank Withdrawal': 'Bank Withdrawal',
			'Bank Deposit': 'Bank Deposit'
		}
        if self.hidden_service in direct_services:
            if direct_services[self.hidden_service] == "Bank Withdrawal":
                if self.terminal == "ZB POS":
                    self.transaction_type = "Cash-Out"
                elif self.terminal == "CBZ POS":
                    self.transaction_type = "Cash-Out"

    def validate(self):
        """Validate the transaction and calculate income."""
        if self.hidden_service == "CBZ Bank" and self.terminal != "CBZ POS":
            frappe.throw("For CBZ Bank service, terminal must be 'CBZ POS'.")
        if self.hidden_service == "ZB Bank" and self.terminal != "ZB POS":
            frappe.throw("For ZB Bank service, terminal must be 'ZB POS'.")
        try:
            self.income = self.calculate_income()
        except Exception as e:
            frappe.throw(f"Error calculating income: {str(e)}")

    def before_save(self):
        # save till
        if not self.till:
            user = frappe.session.user
            till = frappe.db.get_value("Teller", {"name": user}, "select_till")
            if till:
                self.till = till
        direct_services = {
			'Bank Withdrawal': 'Bank Withdrawal',
			'Bank Deposit': 'Bank Deposit'
		}
        if self.hidden_service in direct_services:
            if direct_services[self.hidden_service] == "Bank Withdrawal":
                if self.terminal == "ZB POS":
                    self.transaction_type = "Cash-Out"
                elif self.terminal == "CBZ POS":
                    self.transaction_type = "Cash-Out"

    def calculate_income(self) -> float:
        """
        Calculate income based on service formula and transaction type.

        Returns:
            float: Calculated income amount
        """
        if not self._has_required_fields():
            return 0.0

        service_doc = self._get_service_document()
        if not service_doc or not service_doc.income_formula:
            return 0.0

        try:
            variables = self._get_formula_variables()
            validated_formula = self._validate_and_prepare_formula(
                service_doc.income_formula, variables
            )
            return self._safe_evaluate_formula(validated_formula, variables)

        except Exception as e:
            frappe.log_error(
                message=f"Income calculation error: {str(e)}",
                title="AB Transaction Income Calculation"
            )
            frappe.throw("Error calculating income. Please check the service formula.")

    def _has_required_fields(self) -> bool:
        """Check if required fields are present."""
        return bool(self.service and self.amount)

    def _get_service_document(self):
        """Get the service document safely."""
        try:
            return frappe.get_doc("AB Service", self.service)
        except frappe.DoesNotExistError:
            frappe.throw(f"Service '{self.service}' does not exist")
        except Exception:
            frappe.throw("Error retrieving service information")

    def _get_formula_variables(self) -> Dict[str, float]:
        """
        Get variables for formula calculation based on transaction type.

        Returns:
            Dict[str, float]: Dictionary of variables for formula
        """
        amount = float(self.amount or 0)

        # Initialize all possible variables to 0
        variables = {
            'cashin_amount': 0.0,
            'cashout_amount': 0.0,
            'swipe_amount': 0.0,
            'other_amount': 0.0,
            'amount': amount
        }

        # Set specific variables based on transaction type
        transaction_type = getattr(self, 'transaction_type', '')
        bank_transaction_type = getattr(self, 'bank_transaction_type', '')

        if transaction_type == "Cash-In":
            variables['cashin_amount'] = amount
        elif transaction_type == "Cash-Out":
            variables['cashout_amount'] = amount
        elif bank_transaction_type == "CBZ Card":
            variables['swipe_amount'] = amount
        elif bank_transaction_type == "Other":
            variables['other_amount'] = amount

        return variables

    def _validate_and_prepare_formula(self, formula: str, variables: Dict[str, float]) -> str:
        """
        Validate and prepare formula for safe evaluation.

        Args:
            formula (str): The income formula from service
            variables (Dict[str, float]): Available variables

        Returns:
            str: Validated and prepared formula

        Raises:
            frappe.ValidationError: If formula contains unsafe elements
        """
        if not formula or not isinstance(formula, str):
            raise frappe.ValidationError("Invalid formula format")

        # Remove whitespace for validation
        formula_clean = formula.replace(' ', '')

        # Check for dangerous patterns
        dangerous_patterns = [
            r'__.*__',  # Dunder methods
            r'import\s+',  # Import statements
            r'exec\s*\(',  # Exec function
            r'eval\s*\(',  # Eval function
            r'open\s*\(',  # File operations
            r'os\.',  # OS module
            r'sys\.',  # Sys module
            r'subprocess',  # Subprocess
            r'frappe\.',  # Frappe methods (except allowed ones)
        ]

        for pattern in dangerous_patterns:
            if re.search(pattern, formula, re.IGNORECASE):
                raise frappe.ValidationError(f"Formula contains unsafe pattern: {pattern}")

        # Validate that formula only contains allowed characters
        allowed_chars = set('0123456789.+-*/() ')
        allowed_chars.update(''.join(self.ALLOWED_FORMULA_VARIABLES))

        if not all(c in allowed_chars for c in formula):
            raise frappe.ValidationError("Formula contains invalid characters")

        # Check that all variables in formula exist in our variables dict
        formula_variables = re.findall(r'[a-zA-Z_][a-zA-Z0-9_]*', formula)
        for var in formula_variables:
            if var not in variables and var not in self.ALLOWED_FUNCTIONS:
                raise frappe.ValidationError(f"Unknown variable in formula: {var}")

        return formula

    def _safe_evaluate_formula(self, formula: str, variables: Dict[str, float]) -> float:
        """
        Safely evaluate the formula using restricted environment.

        Args:
            formula (str): Validated formula
            variables (Dict[str, float]): Variables for evaluation

        Returns:
            float: Calculated result
        """
        # Create safe evaluation environment
        safe_dict = {
            '__builtins__': {},
            # Add only safe built-in functions
            'min': min,
            'max': max,
            'abs': abs,
            'round': round,
            # Add variables
            **variables
        }

        try:
            result = eval(formula, safe_dict)

            # Ensure result is a number
            if not isinstance(result, (int, float)):
                raise frappe.ValidationError("Formula must return a numeric value")

            # Convert to float and validate
            result_float = float(result)

            # Check for invalid results
            if not self._is_valid_number(result_float):
                raise frappe.ValidationError("Formula resulted in invalid number")

            return result_float

        except ZeroDivisionError:
            frappe.throw("Division by zero in income formula")
        except (ValueError, TypeError) as e:
            frappe.throw(f"Invalid calculation in formula: {str(e)}")
        except Exception as e:
            frappe.throw(f"Error evaluating formula: {str(e)}")

    def _is_valid_number(self, value: float) -> bool:
        """Check if the number is valid (not NaN or infinite)."""
        import math
        return not (math.isnan(value) or math.isinf(value))

    def get_income_breakdown(self) -> Dict[str, Any]:
        """
        Get detailed breakdown of income calculation for debugging/auditing.

        Returns:
            Dict[str, Any]: Breakdown information
        """
        if not self._has_required_fields():
            return {'error': 'Missing required fields'}

        try:
            service_doc = self._get_service_document()
            variables = self._get_formula_variables()

            return {
                'service': self.service,
                'formula': service_doc.income_formula if service_doc else None,
                'variables': variables,
                'calculated_income': self.income or 0,
                'transaction_type': getattr(self, 'transaction_type', ''),
                'bank_transaction_type': getattr(self, 'bank_transaction_type', ''),
                'amount': self.amount
            }
        except Exception as e:
            return {'error': str(e)}

    # def on_submit(self):
    #     if self.terminal == "ZB POS":
    #         bank = "ZB"
    #     elif self.terminal == "CBZ POS":
    #         bank = "CBZ"
    #     if bank:
    #         deduct_bank_balances(bank, self.branch, self.currency, self.amount)



@frappe.whitelist()
def create_ab_transaction(posting_date, bank, currency, amount, customer_name, service=None, branch=None):
    print("Create AB Transaction called===================", posting_date, bank, currency, amount, customer_name, service, branch)
    """Create AB Transaction for bank openings"""

    # Get branch from user if not provided
    if not branch:

        user = frappe.session.user
        branch = frappe.get_value("User", user, "branch")
        if user !=  "Administrator" :
            if not branch :
                frappe.throw("Branch is required if user does not have a default branch set.")

    # Create and submit transaction
    doc = frappe.get_doc({
        "doctype": "AB Transaction",
        "posting_date": posting_date,
        "bank": bank,
        "currency": currency,
        "amount": amount,
        "service": service,
        "branch": branch,
        "customer_name": customer_name,
        "transaction_type": "Cash-In",
        "docstatus": 1,
        "hidden_service": 'Bank Deposit',
        "terminal": f"{bank} POS",
    })
    doc.insert(ignore_permissions=True)



    frappe.db.commit()

    return {
        "success": True,
        "message": "Transaction created successfully",
        "name": doc.name
    }

def reverse_transactions(doc, method):
    print("Reversing.................>.", doc.name)

def update_bank_balances(doc, method):
    print("===update_bank_balances==================")
    """
    Update bank balances in Branch or Company child table
    Args:
        bank (str): Bank name (CBZ Bank or ZB Bank)
        branch (str): Branch name
        currency (str): Currency code (USD or ZWIG)
        amount (float): Amount to add/deduct
        operator (str): Operation type (+ or -)
        transaction_type (str): Transaction type (Cash-In or Cash-Out)
    """
    terminal = doc.terminal
    branch = doc.branch
    currency = doc.currency
    amount = doc.amount
    transaction_type = doc.transaction_type

    if transaction_type == "Cash-In":
        operator = "+"
    elif transaction_type == "Cash-Out":
        operator = "-"

    try:
        amount = float(amount)
    except (ValueError, TypeError):
        frappe.throw(f"Invalid amount: {amount}")

    # Validate operator
    if operator not in ["+", "-"]:
        frappe.throw(f"Invalid operator: {operator}. Supported operators: +, -")

    # Validate transaction_type
    if transaction_type not in ["Cash-In", "Cash-Out"]:
        frappe.throw(f"Invalid transaction type: {transaction_type}. Supported types: Cash-In, Cash-Out")

    # Validate currency
    if currency not in ["USD", "ZWIG"]:
        frappe.throw(f"Invalid currency: {currency}. Supported currencies: USD, ZWIG")

    # Determine the actual operation based on operator
    # operator "+" means add to balance, "-" means deduct from balance
    operation_multiplier = 1 if operator == "+" else -1

    # Determine amount field based on currency
    amount_field = "usd_amount" if currency == "USD" else "zig_amount"

    if terminal == "CBZ POS":
        # Update Branch child table - directly query Bank child table
        bank_record = frappe.db.get_value(
            "Bank",
            {"parent": branch, "parenttype": "Branch"},
            ["name", amount_field],
            as_dict=True
        )

        if not bank_record:
            frappe.throw(f"CBZ Bank account not found for branch '{branch}'")

        # Get current balance
        current_balance = bank_record.get(amount_field, 0) or 0.0

        # Calculate new balance based on operator
        new_balance = current_balance + (amount * operation_multiplier)

        # Prevent negative balance
        if new_balance < 0:
            frappe.throw(
                f"Insufficient balance in CBZ Bank ({currency}). "
                f"Available: {current_balance}, Attempted: {abs(amount)} ({transaction_type})"
            )

        # Update the balance directly
        frappe.db.set_value("Bank", bank_record.name, amount_field, new_balance)

        # Dynamic message based on transaction type
        action = "credited to" if operator == "+" else "debited from"
        frappe.msgprint(
            f"{currency} {amount} {action} CBZ Bank for {branch}. "
            f"Transaction: {transaction_type}. New Balance: {new_balance}"
        )

    elif terminal == "ZB POS":
        # Get user's company
        user = frappe.session.user
        company = frappe.db.get_value("User", user, "company")

        if not company:
            frappe.throw("Company is required to update ZB Bank balance")

        # Determine field name for ZB Bank
        zb_amount_field = "zig_amount" if currency == "ZWIG" else "usd_amount"

        # Update Company child table - directly query Bank child table
        bank_record = frappe.db.get_value(
            "Company Banks",
            {"parent": company, "parenttype": "Company"},
            ["name", zb_amount_field],
            as_dict=True
        )

        if not bank_record:
            frappe.throw(f"ZB Bank account not found for company '{company}'")

        # Get current balance
        current_balance = bank_record.get(zb_amount_field, 0) or 0.0

        # Calculate new balance based on operator
        new_balance = current_balance + (amount * operation_multiplier)

        # Prevent negative balance
        if new_balance < 0:
            frappe.throw(
                f"Insufficient balance in ZB Bank ({currency}). "
                f"Available: {current_balance}, Attempted: {abs(amount)} ({transaction_type})"
            )

        # Update the balance directly
        frappe.db.set_value("Company Banks", bank_record.name, zb_amount_field, new_balance)

        # Dynamic message based on transaction type
        action = "credited to" if operator == "+" else "debited from"
        frappe.msgprint(
            f"{currency} {amount} {action} ZB Bank for {company}. "
            f"Transaction: {transaction_type}. New Balance: {new_balance}"
        )

    else:
        frappe.throw(f"Unsupported bank: {terminal}. Supported banks: CBZ Bank, ZB Bank")

    frappe.db.commit()

