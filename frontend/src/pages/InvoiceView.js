import { useParams, useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import API from "../api";
import "../styles/InvoiceView.css";

function InvoiceView() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [invoice, setInvoice] = useState(null);

  useEffect(() => {
    const fetchInvoice = async () => {
      try {
        const res = await API.get(`/invoice/${id}`);
        setInvoice(res.data);
      } catch {
        alert("Failed to load invoice ❌");
      }
    };

    fetchInvoice();
  }, [id]);

  if (!invoice) return <h2 className="loading">Loading...</h2>;

  return (
    <div className="invoice-view-container">

      <div className="invoice-header">
        <div>
          <h1>Invoice {invoice.invoice_number}</h1>
          <span className={`status-badge ${invoice.status.toLowerCase()}`}>
            {invoice.status}
          </span>
        </div>

        <button className="back-btn" onClick={() => navigate("/invoices")}>
          ← Back
        </button>
      </div>

      <div className="invoice-card">

        
        <div className="section">
          <h3>Company Information</h3>
          <p>123 Business Street, Tech City</p>
        </div>

        
        <div className="grid">

          <div>
            <h3>Client Information</h3>
            <p>{invoice.customer_name}</p>
            <p>{invoice.customer_email}</p>
          </div>

          <div>
            <h3>Invoice Details</h3>
            <p>Issue Date: {invoice.issue_date}</p>
            <p>Due Date: {invoice.due_date}</p>
            <p>Payment Method: {invoice.payment_method}</p>
            <p>Status: {invoice.status}</p>
          </div>

        </div>

        
        <div className="section">
          <h3>Product Details</h3>
          <p>{invoice.product_name}</p>
          <p>Quantity: {invoice.quantity}</p>
          <p>Unit Price: ₹{invoice.unit_price}</p>
          <p>Tax: {invoice.tax_percentage}%</p>
          <p>Discount: {invoice.discount_percentage}%</p>
        </div>

        
        <div className="section total-section">
          <p>Subtotal: ₹{invoice.subtotal}</p>
          <p>Tax: ₹{invoice.tax_amount}</p>
          <p>Discount: ₹{invoice.discount_amount}</p>
          <h2>Grand Total: ₹{invoice.total_amount}</h2>
        </div>

      </div>
    </div>
  );
}

export default InvoiceView;