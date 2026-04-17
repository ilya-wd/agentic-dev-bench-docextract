from datetime import date

from pydantic import BaseModel, Field


class LineItem(BaseModel):
    description: str = Field(..., description="Description of the line item")
    quantity: float = Field(..., ge=0, description="Quantity")
    unit_price: float = Field(..., ge=0, description="Price per unit")
    total: float = Field(..., ge=0, description="Line item total")


class Invoice(BaseModel):
    vendor_name: str = Field(..., description="Name of the vendor/seller")
    invoice_number: str = Field(..., description="Invoice identifier")
    invoice_date: date = Field(..., description="Date of the invoice")
    due_date: date | None = Field(None, description="Payment due date, if present")
    line_items: list[LineItem] = Field(..., min_length=1, description="List of line items")
    subtotal: float = Field(..., ge=0, description="Sum before tax")
    tax_amount: float | None = Field(None, ge=0, description="Tax amount, if present")
    total_amount: float = Field(..., ge=0, description="Total amount due")
    currency: str = Field(default="USD", description="Three-letter currency code")
    notes: str | None = Field(None, description="Additional notes, if present")
