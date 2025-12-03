# Copyright (c) 2025, tafadzwa barwa and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import re
from typing import Dict, Any, Optional


class ABBTransaction(Document):
    """
    ABB Transaction document class for handling various transaction types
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

    def validate(self):
        """Validate the transaction and calculate income."""
        try:
            self.income = self.calculate_income()
        except Exception as e:
            frappe.throw(f"Error calculating income: {str(e)}")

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
                title="ABB Transaction Income Calculation"
            )
            frappe.throw("Error calculating income. Please check the service formula.")

    def _has_required_fields(self) -> bool:
        """Check if required fields are present."""
        return bool(self.service and self.amount)

    def _get_service_document(self):
        """Get the service document safely."""
        try:
            return frappe.get_doc("ABB Service", self.service)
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
